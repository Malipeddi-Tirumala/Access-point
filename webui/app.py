from flask import Flask, render_template, request, redirect
import subprocess

HOSTAPD_CONF = "/etc/hostapd/hostapd.conf"

app = Flask(__name__)

def read_config():
    config = {}
    with open(HOSTAPD_CONF) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                config[k] = v
    return config

def write_config(ssid, security, password):
    with open(HOSTAPD_CONF, "w") as f:
        f.write(f"interface=wlan0\n")
        f.write(f"driver=nl80211\n")
        f.write(f"ssid={ssid}\n")
        f.write(f"hw_mode=g\n")
        f.write(f"channel=6\n")
        f.write(f"wmm_enabled=1\n")
        f.write(f"ieee80211n=1\n")

        if security == "open":
            f.write("auth_algs=1\n")
            f.write("wpa=0\n")
        else:
            f.write("wpa=2\n")
            f.write("wpa_key_mgmt=WPA-PSK\n")
            f.write("rsn_pairwise=CCMP\n")
            f.write(f"wpa_passphrase={password}\n")

def restart_ap():
    subprocess.run(["sudo", "systemctl", "restart", "hostapd"])

def get_connected_clients():
    result = subprocess.getoutput("iw dev wlan0 station dump")
    clients = []
    for line in result.splitlines():
        if line.startswith("Station"):
            clients.append(line.split()[1])
    return clients

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        ssid = request.form["ssid"]
        security = request.form["security"]
        password = request.form.get("password", "")
        write_config(ssid, security, password)
        restart_ap()
        return redirect("/")

    config = read_config()
    clients = get_connected_clients()
    return render_template(
        "index.html",
        ssid=config.get("ssid", ""),
        security="open" if config.get("wpa", "0") == "0" else "wpa2",
        clients=clients
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
