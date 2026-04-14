from flask import Flask, request
import socket
import subprocess

from oled import *
import threading
from ir import ir_listener

app = Flask(__name__)

# CONFIG: Your Windows PC IP
pc_ip = "192.168.0.13"
pc_port = 5005
pc_mac = "00:D8:61:7A:51:83" 

def send_to_pc(command):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(command.encode(), (pc_ip, pc_port))

@app.route('/power/<power>')
def power_control(power):
    if power == "power":
        logo()
        subprocess.run(["wakeonlan", "-i", pc_ip, pc_mac])
        send_to_pc("POWER")
        return "PC powered on", 200
    elif power == "shut":
        clear()
        return "Screen cleared", 200
    return "Invalid Direction", 400

@app.route('/error/')
def error():
    error_message = request.args.get('msg', 'Unknown Error')
    return "e", 200

@app.route('/volume/<direction>')
def volume_control(direction):
    if direction == "up":
        send_to_pc("UP")
        return "Volume Increased", 200
    elif direction == "down":
        send_to_pc("DOWN")
        return "Volume Decreased", 200
    return "Invalid Direction", 400

@app.route('/volume/')
def volume_disp_spo():
    vol = request.args.get('spo')
    spotify_vol(int(vol))
    return f"received {vol}", 200
@app.route('/volume/')
def volume_disp_fir():
    vol = request.args.get('fir')
    firefox_vol(int(vol))
    return f"received fir {vol}", 200

@app.route('/play/<state>')
def play_control(state):
    if state == "pause":
        send_to_pc("PAUSE")
        return "pause", 200
    elif state == "next":
        send_to_pc("NEXT")
        return "next", 200
    else:
        send_to_pc("PREV")
        return "previous", 200
    return "Invalid Direction", 400
@app.route('/play/')
def play_action():
    what = request.args.get('play')
    play_change(what)
    return f"received {what}", 200

@app.route('/prog/<num>')
def prog_change(num):
    if num == "zero":
        prog_switch("main")
        return "main", 200
    elif num == "one":
        prog_switch("spotify")
        return "spotify", 200
    elif num == "two":
        prog_switch("firefox")
        return "firefox", 200
    else:
        prog_switch("discord")
        return "discord", 200
    return "Invalid Direction", 400

if __name__ == '__main__':
    # Run on Port 5000, accessible to your whole network
    ir_thread = threading.Thread(target=ir_listener, daemon=True)
    ir_thread.start()
    
    app.run(host='0.0.0.0', port=5000, use_reloader=False)