# -*- coding: utf-8 -*-
import os
import sys
import time
import socket
import threading
import json
import base64
import logging
import subprocess
import ssl
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

import addonHandler
import tones

from .. import plugin_state
from .. import vision_config

log = logging.getLogger(__name__)
addonHandler.initTranslation()


def get_local_ip():
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
	try:
		s.connect(("10.255.255.255", 1))
		ip = s.getsockname()[0]
	except Exception:
		ip = "127.0.0.1"
	finally:
		s.close()
	return ip


def get_phone_camera_url(port=None):
	if port is None:
		try:
			import config as nvda_config
			port = nvda_config.conf["VisionAssistant"].get("phone_camera_port", 8765)
		except Exception:
			port = 8765
	ip = get_local_ip()
	return f"https://{ip}:{port}"


def _der_encode_length(length):
	if length < 0x80:
		return bytes([length])
	elif length <= 0xFF:
		return bytes([0x81, length])
	elif length <= 0xFFFF:
		return bytes([0x82, (length >> 8) & 0xFF, length & 0xFF])
	raise ValueError("Length too large")


def _der_encode_integer(val_bytes):
	if val_bytes[0] & 0x80:
		val_bytes = b"\x00" + val_bytes
	return b"\x02" + _der_encode_length(len(val_bytes)) + val_bytes


def _der_encode_sequence(content):
	return b"\x30" + _der_encode_length(len(content)) + content


def ensure_certificate():
	data_dir = getattr(vision_config, "DATA_DIR", "")
	if not data_dir or not os.path.exists(data_dir):
		data_dir = os.path.dirname(os.path.abspath(__file__))
	cert_path = os.path.join(data_dir, "phone_camera_cert.pem")
	key_path = os.path.join(data_dir, "phone_camera_key.pem")
	ip_path = os.path.join(data_dir, "phone_camera_ip.txt")

	current_ip = get_local_ip()
	cached_ip = ""
	if os.path.exists(ip_path):
		try:
			with open(ip_path, "r", encoding="utf-8") as f:
				cached_ip = f.read().strip()
		except Exception:
			cached_ip = ""

	if os.path.exists(cert_path) and os.path.exists(key_path) and cached_ip == current_ip:
		return cert_path, key_path

	hostname = socket.gethostname()
	host_local = f"{hostname.lower()}.local"

	ps_script = f"""
$rsa = [System.Security.Cryptography.RSA]::Create(2048)
$req = New-Object System.Security.Cryptography.X509Certificates.CertificateRequest(
    'CN=VisionAssistant Phone Camera',
    $rsa,
    [System.Security.Cryptography.HashAlgorithmName]::SHA256,
    [System.Security.Cryptography.RSASignaturePadding]::Pkcs1
)
$san = New-Object System.Security.Cryptography.X509Certificates.SubjectAlternativeNameBuilder
$san.AddIpAddress([System.Net.IPAddress]::Parse('{current_ip}'))
$san.AddIpAddress([System.Net.IPAddress]::Parse('127.0.0.1'))
$san.AddDnsName('localhost')
$san.AddDnsName('{host_local}')
$req.CertificateExtensions.Add($san.Build())
$cert = $req.CreateSelfSigned([DateTimeOffset]::UtcNow.AddDays(-1), [DateTimeOffset]::UtcNow.AddYears(5))
$certBytes = $cert.Export([System.Security.Cryptography.X509Certificates.X509ContentType]::Cert)

$p = $rsa.ExportParameters($true)
$obj = @{{
    Cert = [Convert]::ToBase64String($certBytes)
    Mod = [Convert]::ToBase64String($p.Modulus)
    Exp = [Convert]::ToBase64String($p.Exponent)
    D = [Convert]::ToBase64String($p.D)
    P = [Convert]::ToBase64String($p.P)
    Q = [Convert]::ToBase64String($p.Q)
    DP = [Convert]::ToBase64String($p.DP)
    DQ = [Convert]::ToBase64String($p.DQ)
    IQ = [Convert]::ToBase64String($p.InverseQ)
}}
ConvertTo-Json $obj -Compress
"""
	encoded_cmd = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
	creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
	proc = subprocess.run(
		["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", encoded_cmd],
		capture_output=True,
		text=True,
		creationflags=creationflags,
	)

	lines = [line.strip() for line in proc.stdout.splitlines() if line.strip().startswith("{") and line.strip().endswith("}")]
	if not lines:
		raise RuntimeError(f"Certificate generation failed: {proc.stderr or proc.stdout}")

	data = json.loads(lines[0])
	cert_b64 = data["Cert"]
	cert_b64_lines = "\n".join(cert_b64[i : i + 64] for i in range(0, len(cert_b64), 64))

	seq_parts = [
		_der_encode_integer(b"\x00"),
		_der_encode_integer(base64.b64decode(data["Mod"])),
		_der_encode_integer(base64.b64decode(data["Exp"])),
		_der_encode_integer(base64.b64decode(data["D"])),
		_der_encode_integer(base64.b64decode(data["P"])),
		_der_encode_integer(base64.b64decode(data["Q"])),
		_der_encode_integer(base64.b64decode(data["DP"])),
		_der_encode_integer(base64.b64decode(data["DQ"])),
		_der_encode_integer(base64.b64decode(data["IQ"])),
	]
	rsa_der = _der_encode_sequence(b"".join(seq_parts))
	rsa_key_b64 = base64.b64encode(rsa_der).decode("ascii")
	rsa_key_b64_lines = "\n".join(rsa_key_b64[i : i + 64] for i in range(0, len(rsa_key_b64), 64))

	cert_pem = f"-----BEGIN CERTIFICATE-----\n{cert_b64_lines}\n-----END CERTIFICATE-----\n"
	key_pem = f"-----BEGIN RSA PRIVATE KEY-----\n{rsa_key_b64_lines}\n-----END RSA PRIVATE KEY-----\n"

	with open(cert_path, "w", encoding="utf-8") as f:
		f.write(cert_pem)
	with open(key_path, "w", encoding="utf-8") as f:
		f.write(key_pem)
	with open(ip_path, "w", encoding="utf-8") as f:
		f.write(current_ip)

	return cert_path, key_path


def export_certificate(target_path):
	cert_path, _ = ensure_certificate()
	with open(cert_path, "rb") as src, open(target_path, "wb") as dst:
		dst.write(src.read())


def _build_html_page():
	strings = {
		# Translators: Title of the Phone Camera web page. {name} is the add-on name.
		"title": _("{name} - Phone Camera").format(name=vision_config.ADDON_NAME),
		# Translators: Status on Phone Camera web page when connected to the add-on. {name} is the add-on name.
		"status_connected": _("Connected to {name}").format(name=vision_config.ADDON_NAME),
		# Translators: Status on Phone Camera web page when connecting or waiting for the add-on. {name} is the add-on name.
		"status_connecting": _("Connecting to {name}...").format(name=vision_config.ADDON_NAME),
		# Translators: Status on Phone Camera web page when camera is active and streaming. {name} is the add-on name.
		"status_streaming": _("Camera is streaming to {name}.").format(name=vision_config.ADDON_NAME),
		# Translators: Status on Phone Camera web page when camera is stopped.
		"status_stopped": _("Camera is stopped."),
		# Translators: Error message on Phone Camera web page when camera permission is denied or camera is unavailable.
		"error_camera": _("Camera access denied or unavailable."),
		# Translators: Button on Phone Camera web page to start camera streaming.
		"btn_start": _("Start Camera"),
		# Translators: Button on Phone Camera web page to stop camera streaming.
		"btn_stop": _("Stop Camera"),
		# Translators: Button on Phone Camera web page to switch between front and rear cameras.
		"btn_switch": _("Switch Camera"),
		# Translators: Button on Phone Camera web page to turn the camera flashlight on.
		"btn_torch_on": _("Turn Flashlight On"),
		# Translators: Button on Phone Camera web page to turn the camera flashlight off.
		"btn_torch_off": _("Turn Flashlight Off"),
		# Translators: Message on Phone Camera web page when flashlight is not supported on the active camera.
		"torch_unsupported": _("Flashlight not supported on this camera."),
		# Translators: Label for the active camera state.
		"label_camera": _("Camera:"),
		# Translators: Label for the active flashlight state.
		"label_flashlight": _("Flashlight:"),
		# Translators: Name of the rear/back camera on the mobile web page.
		"camera_back": _("Back Camera"),
		# Translators: Name of the front (selfie) camera on the mobile web page.
		"camera_front": _("Front Camera"),
		# Translators: Spoken status when camera is switched to the back camera.
		"switched_to_back": _("Switched to back camera."),
		# Translators: Spoken status when camera is switched to the front camera.
		"switched_to_front": _("Switched to front camera."),
		# Translators: State indicating a feature is currently turned on.
		"state_on": _("On"),
		# Translators: State indicating a feature is currently turned off.
		"state_off": _("Off"),
		# Translators: State indicating camera is actively streaming.
		"state_streaming": _("Streaming"),
		# Translators: State indicating camera is stopped.
		"state_stopped": _("Stopped"),
	}
	strings_json = json.dumps(strings)

	return f"""<!DOCTYPE html>
<html dir="auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<title>{strings["title"]}</title>
<style>
* {{ box-sizing: border-box; }}
body {{
	font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
	margin: 0;
	padding: 16px;
	background: #121212;
	color: #ffffff;
	display: flex;
	flex-direction: column;
	align-items: center;
	min-height: 100vh;
}}
h1 {{ font-size: 1.5rem; margin: 0 0 16px 0; text-align: center; }}
#status {{
	width: 100%;
	max-width: 480px;
	padding: 14px;
	border-radius: 8px;
	background: #1e1e1e;
	border: 1px solid #333;
	font-size: 1.1rem;
	text-align: center;
	margin-bottom: 16px;
	font-weight: 600;
}}
video {{
	width: 100%;
	max-width: 480px;
	max-height: 40vh;
	background: #000;
	border-radius: 8px;
	margin-bottom: 16px;
	object-fit: cover;
}}
.controls {{
	width: 100%;
	max-width: 480px;
	display: flex;
	flex-direction: column;
	gap: 12px;
}}
.info-card {{
	width: 100%;
	max-width: 480px;
	padding: 12px 16px;
	border-radius: 8px;
	background: #1e1e1e;
	border: 1px solid #333;
	font-size: 1.05rem;
	margin-bottom: 16px;
	display: flex;
	flex-direction: column;
	gap: 8px;
}}
.info-row {{
	display: flex;
	justify-content: space-between;
	align-items: center;
}}
.info-label {{
	color: #9ca3af;
	font-weight: 500;
}}
.info-val {{
	font-weight: bold;
	color: #ffffff;
}}
button {{
	width: 100%;
	min-height: 54px;
	font-size: 1.15rem;
	font-weight: bold;
	border: none;
	border-radius: 8px;
	cursor: pointer;
	padding: 12px 16px;
	background: #2563eb;
	color: #ffffff;
	touch-action: manipulation;
}}
button:active {{ filter: brightness(0.85); }}
button:disabled {{ background: #4b5563; color: #9ca3af; cursor: not-allowed; }}
#btn-stop {{ background: #dc2626; }}
#btn-torch {{ background: #4f46e5; }}
#btn-switch {{ background: #059669; }}
</style>
</head>
<body>
<h1>{strings["title"]}</h1>
<div id="status" role="status" aria-live="polite">{strings["status_connecting"]}</div>
<div class="info-card" role="region" aria-label="Camera Details">
	<div class="info-row"><span class="info-label">{strings["label_camera"]}</span> <span id="info-cam" class="info-val">{strings["camera_back"]} &bull; {strings["state_streaming"]}</span></div>
	<div class="info-row"><span class="info-label">{strings["label_flashlight"]}</span> <span id="info-torch" class="info-val">{strings["state_off"]}</span></div>
</div>
<video id="video" playsinline autoplay muted></video>
<canvas id="canvas" style="display:none;"></canvas>
<div class="controls">
	<button id="btn-toggle" type="button">{strings["btn_stop"]}</button>
	<button id="btn-switch" type="button">{strings["btn_switch"]}</button>
	<button id="btn-torch" type="button">{strings["btn_torch_on"]}</button>
</div>
<script>
window.I18N = {strings_json};
const I18N = window.I18N;
let stream = null;
let facingMode = "environment";
let isRunning = false;
let torchOn = false;
let frameTimer = null;
let wakeLock = null;

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const statusDiv = document.getElementById("status");
const btnToggle = document.getElementById("btn-toggle");
const btnSwitch = document.getElementById("btn-switch");
const btnTorch = document.getElementById("btn-torch");

function updateUiState() {{
	const camName = (facingMode === "environment") ? I18N.camera_back : I18N.camera_front;
	const streamState = isRunning ? I18N.state_streaming : I18N.state_stopped;
	const torchState = torchOn ? I18N.state_on : I18N.state_off;

	const infoCam = document.getElementById("info-cam");
	if (infoCam) infoCam.textContent = camName + " \u2022 " + streamState;
	const infoTorch = document.getElementById("info-torch");
	if (infoTorch) infoTorch.textContent = torchState;

	btnToggle.textContent = isRunning ? (I18N.btn_stop + " (" + streamState + ")") : (I18N.btn_start + " (" + streamState + ")");
	btnSwitch.textContent = I18N.btn_switch + " (" + camName + ")";
	btnTorch.textContent = I18N.label_flashlight + " " + torchState;
	btnTorch.setAttribute("aria-pressed", torchOn ? "true" : "false");
}}

async function requestWakeLock() {{
	if ("wakeLock" in navigator) {{
		try {{
			wakeLock = await navigator.wakeLock.request("screen");
		}} catch (e) {{}}
	}}
}}

async function startCamera() {{
	if (stream) {{
		stopCamera();
	}}
	try {{
		stream = await navigator.mediaDevices.getUserMedia({{
			video: {{
				facingMode: facingMode,
				width: {{ ideal: 1280 }},
				height: {{ ideal: 720 }}
			}},
			audio: false
		}});
		video.srcObject = stream;
		await video.play();
		isRunning = true;
		statusDiv.textContent = I18N.status_streaming;
		btnToggle.style.backgroundColor = "#dc2626";
		torchOn = false;
		updateUiState();
		requestWakeLock();
		startStreamingLoop();
	}} catch (err) {{
		statusDiv.textContent = I18N.error_camera;
		isRunning = false;
		btnToggle.style.backgroundColor = "#2563eb";
		updateUiState();
	}}
}}

function stopCamera() {{
	if (frameTimer) {{
		clearInterval(frameTimer);
		frameTimer = null;
	}}
	if (stream) {{
		stream.getTracks().forEach(t => t.stop());
		stream = null;
	}}
	isRunning = false;
	torchOn = false;
	statusDiv.textContent = I18N.status_stopped;
	btnToggle.style.backgroundColor = "#2563eb";
	updateUiState();
	if (wakeLock) {{
		wakeLock.release().catch(() => {{}});
		wakeLock = null;
	}}
}}

function startStreamingLoop() {{
	if (frameTimer) clearInterval(frameTimer);
	frameTimer = setInterval(captureAndSendFrame, 1000);
}}

function captureAndSendFrame() {{
	if (!isRunning || !video.videoWidth || !video.videoHeight) return;
	const maxDim = 1024;
	let w = video.videoWidth;
	let h = video.videoHeight;
	if (w > maxDim || h > maxDim) {{
		if (w > h) {{
			h = Math.round(h * (maxDim / w));
			w = maxDim;
		}} else {{
			w = Math.round(w * (maxDim / h));
			h = maxDim;
		}}
	}}
	canvas.width = w;
	canvas.height = h;
	const ctx = canvas.getContext("2d");
	ctx.drawImage(video, 0, 0, w, h);
	canvas.toBlob(blob => {{
		if (blob && isRunning) {{
			fetch("/frame", {{
				method: "POST",
				body: blob,
				headers: {{ "Content-Type": "image/jpeg" }}
			}}).then(res => {{
				if (res.ok) {{
					if (statusDiv.textContent !== I18N.status_streaming) {{
						statusDiv.textContent = I18N.status_streaming;
					}}
				}}
			}}).catch(() => {{}});
		}}
	}}, "image/jpeg", 0.8);
}}

btnToggle.addEventListener("click", () => {{
	if (isRunning) stopCamera();
	else startCamera();
}});

btnSwitch.addEventListener("click", async () => {{
	facingMode = (facingMode === "environment") ? "user" : "environment";
	const announced = (facingMode === "environment") ? I18N.switched_to_back : I18N.switched_to_front;
	if (isRunning) {{
		await startCamera();
	}} else {{
		updateUiState();
	}}
	statusDiv.textContent = announced;
}});

btnTorch.addEventListener("click", async () => {{
	if (!stream) return;
	const track = stream.getVideoTracks()[0];
	if (!track) return;
	const caps = track.getCapabilities ? track.getCapabilities() : {{}};
	if (!caps.torch) {{
		statusDiv.textContent = I18N.torch_unsupported;
		return;
	}}
	try {{
		torchOn = !torchOn;
		await track.applyConstraints({{ advanced: [{{ torch: torchOn }}] }});
		updateUiState();
		statusDiv.textContent = I18N.label_flashlight + " " + (torchOn ? I18N.state_on : I18N.state_off);
	}} catch (e) {{
		statusDiv.textContent = I18N.torch_unsupported;
	}}
}});

window.addEventListener("pagehide", () => {{
	if (navigator.sendBeacon) {{
		navigator.sendBeacon("/disconnect");
	}}
}});

updateUiState();
startCamera();
</script>
</body>
</html>"""


class _PhoneCameraHTTPHandler(BaseHTTPRequestHandler):
	server_source = None

	def log_message(self, format, *args):
		log.debug("PhoneCameraServer: " + format, *args)

	def do_GET(self):
		if self.path == "/" or self.path.startswith("/index.html"):
			html = _build_html_page().encode("utf-8")
			self.send_response(200)
			self.send_header("Content-Type", "text/html; charset=utf-8")
			self.send_header("Content-Length", str(len(html)))
			self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
			self.end_headers()
			self.wfile.write(html)
		elif self.path in ("/cert.pem", "/cert.crt"):
			try:
				cert_path, _ = ensure_certificate()
				with open(cert_path, "rb") as f:
					data = f.read()
				self.send_response(200)
				self.send_header("Content-Type", "application/x-x509-ca-cert")
				self.send_header("Content-Length", str(len(data)))
				self.send_header("Content-Disposition", 'attachment; filename="phone_camera_cert.pem"')
				self.end_headers()
				self.wfile.write(data)
			except Exception:
				self.send_error(500)
		elif self.path == "/ping":
			self.send_response(200)
			self.send_header("Content-Type", "application/json")
			self.end_headers()
			self.wfile.write(b'{"status":"ok"}')
		else:
			self.send_error(404)

	def do_POST(self):
		if self.path == "/frame":
			length = int(self.headers.get("Content-Length", 0))
			if length <= 0 or length > 5 * 1024 * 1024:
				self.send_error(400)
				return
			data = self.rfile.read(length)
			if len(data) >= 2 and data[:2] == b"\xff\xd8":
				src = getattr(self, "server_source", None)
				if src:
					src._on_frame_received(data)
				self.send_response(200)
				self.send_header("Content-Type", "application/json")
				self.end_headers()
				self.wfile.write(b'{"status":"ok"}')
			else:
				self.send_error(400)
		elif self.path == "/disconnect":
			src = getattr(self, "server_source", None)
			if src:
				src._on_phone_disconnected()
			self.send_response(200)
			self.end_headers()
		else:
			self.send_error(404)


class PhoneCameraSource:
	MAX_FRAME_AGE = 5.0
	is_phone = True

	def __init__(self, port=None, on_status_change=None):
		if port is None:
			try:
				import config as nvda_config
				port = nvda_config.conf["VisionAssistant"].get("phone_camera_port", 8765)
			except Exception:
				port = 8765
		self.port = int(port)
		self.on_status_change = on_status_change
		self._latest = None
		self._latest_time = 0.0
		self._lock = threading.Lock()
		self._server = None
		self._thread = None
		self._is_connected = False
		self._watchdog_stop = threading.Event()
		self._watchdog_thread = None

	def get_url(self):
		return get_phone_camera_url(self.port)

	def is_connected(self):
		with self._lock:
			return bool(self._latest and (time.monotonic() - self._latest_time <= self.MAX_FRAME_AGE))

	def _on_frame_received(self, jpeg_bytes):
		now = time.monotonic()
		was_connected = False
		with self._lock:
			was_connected = self._is_connected
			self._latest = base64.b64encode(jpeg_bytes).decode("ascii")
			self._latest_time = now
			self._is_connected = True

		if not was_connected:
			try:
				tones.beep(880, 100)
				tones.beep(1320, 150)
			except Exception:
				pass
			# Translators: Notification spoken when the phone camera browser connects to NVDA.
			plugin_state.speak_status(_("Phone camera connected."))
			if self.on_status_change:
				try:
					self.on_status_change(True)
				except Exception as e:
					log.debug(f"Phone status callback failed: {e}")

	def _on_phone_disconnected(self):
		with self._lock:
			if not self._is_connected:
				return
			self._is_connected = False
			self._latest = None
		try:
			tones.beep(440, 150)
		except Exception:
			pass
		# Translators: Notification spoken when the phone camera browser disconnects from NVDA.
		plugin_state.speak_status(_("Phone camera disconnected."))
		if self.on_status_change:
			try:
				self.on_status_change(False)
			except Exception as e:
				log.debug(f"Phone status callback failed: {e}")

	def _watchdog_loop(self):
		while not self._watchdog_stop.wait(2.0):
			with self._lock:
				if self._is_connected and (time.monotonic() - self._latest_time > self.MAX_FRAME_AGE):
					self._is_connected = False
					notify_disconnect = True
				else:
					notify_disconnect = False
			if notify_disconnect:
				try:
					tones.beep(440, 150)
				except Exception:
					pass
				# Translators: Notification spoken when the phone camera stream times out or disconnects.
				plugin_state.speak_status(_("Phone camera disconnected."))
				if self.on_status_change:
					try:
						self.on_status_change(False)
					except Exception as e:
						log.debug(f"Phone status callback failed: {e}")

	def start(self):
		if self._server:
			return
		cert_path, key_path = ensure_certificate()
		handler_cls = type("Handler", (_PhoneCameraHTTPHandler,), {"server_source": self})

		server = ThreadingHTTPServer(("0.0.0.0", self.port), handler_cls)
		ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
		ssl_ctx.load_cert_chain(certfile=cert_path, keyfile=key_path)
		server.socket = ssl_ctx.wrap_socket(server.socket, server_side=True)
		self._server = server

		self._watchdog_stop.clear()
		self._watchdog_thread = threading.Thread(target=self._watchdog_loop, daemon=True)
		self._watchdog_thread.start()

		def _serve():
			try:
				server.serve_forever()
			except Exception as e:
				log.debug(f"Phone camera server loop ended: {e}")

		self._thread = threading.Thread(target=_serve, daemon=True)
		self._thread.start()
		log.info(f"Phone camera server listening on {self.get_url()}")

	def stop(self):
		self._watchdog_stop.set()
		server = self._server
		self._server = None
		if server:
			try:
				server.shutdown()
				server.server_close()
			except Exception as e:
				log.debug(f"Phone camera server shutdown failed: {e}")
		with self._lock:
			self._latest = None
			self._latest_time = 0.0
			self._is_connected = False

	def get_frame(self):
		with self._lock:
			if not self._latest:
				return None
			if time.monotonic() - self._latest_time > self.MAX_FRAME_AGE:
				return None
			return self._latest
