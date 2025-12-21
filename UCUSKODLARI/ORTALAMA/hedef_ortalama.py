import threading
import sys
import json
import time

sys.path.append("../../pymavlink_custom")
from pymavlink_custom import Vehicle

detected_obj = {"cls": None, "pos": None, "dist": None, "screen_res": None}
detected_obj_lock = threading.Lock()

config = json.load(open("./conf.json", "r"))

DRONE_CONF = config["DRONE"]
DRONE_ID = DRONE_CONF["id"]
ALT = DRONE_CONF["alt"]
fov = DRONE_CONF["fov"]
orta_orani = DRONE_CONF["orta-oran"]
gimbal_channel = DRONE_CONF["gimbal"]["channel"]
gimbal_angles = DRONE_CONF["gimbal"]["pwms"]
target_cls = DRONE_CONF["target-cls"]

print(f"{DRONE_ID} id'li drone {target_cls} hedefini ariyor")

#? Drone'dan goruntu isleme
saldiri_camera_handler = image_processing_handler.Handler(stop_event=stop_event)
saldiri_camera_handler.start_proccessing(model_path)
saldiri_camera_handler.show_hide_crosshair(False)
saldiri_camera_handler.show_image(f"Drone {DRONE_ID} kamera goruntusu")
saldiri_camera_handler.set_ters(False)

saldiri_camera_handler.show_hide_box(show=True, oran=config["ORTA-ORAN"])

threading.Thread(target=saldiri_camera_handler.udp_camera_new, args=(config["UDP"]["port"], detected_obj, detected_obj_lock), daemon=True).start()
#threading.Thread(target=saldiri_camera_handler.local_camera, args=(DRONE_ID - 2, detected_obj, detected_obj_lock), daemon=True).start()

while not saldiri_camera_handler.broadcast_started:
    time.sleep(0.5)

#? Ucus hazirligi
servo_pwm = 0
current_servo_pwm = config["GIMBAL"]["pwms"][servo_pwm]
vehicle.set_servo(channel=config["GIMBAL"]["channel"], pwm=current_servo_pwm, drone_id=DRONE_ID)
vehicle.set_mode(mode="GUIDED", drone_id=DRONE_ID)
vehicle.arm_disarm(arm=True, drone_id=DRONE_ID)
vehicle.multiple_takeoff(alt=ALT, drone_id=DRONE_ID)

#? Takeoff
current_alt = 0
start_time = time.time()
while current_alt < ALT * 0.9 and not stop_event.is_set():
    current_alt = vehicle.get_pos(drone_id=DRONE_ID)[2]
    if time.time() - start_time > 2:
        print(f"{DRONE_ID}>> Anlık irtifa: {current_alt} metre")
        start_time = time.time()

home_pos = vehicle.get_pos(drone_id=DRONE_ID)
print(f"{DRONE_ID}>> takeoff yaptı")
    
vehicle.go_to(loc=target_loc, alt=ALT, drone_id=DRONE_ID)

start_time = time.time()
while not stop_event.is_set():
    if time.time() - start_time > 5:
        print(f"{DRONE_ID}>> isaretlenen hedefe gidiyor...")
        start_time = time.time()

    if vehicle.on_location(loc=target_loc, seq=0, sapma=1, drone_id=DRONE_ID):
        print(f"{DRONE_ID}>> isaretlenen hedefe ulaştı")
        break

#? Etrafinda donerek tarama
centered = False
start_time = time.time()
while not stop_event.is_set() and saldiri_camera_handler.running:
    if time.time() - start_time >= 5:
        print(f"{DRONE_ID}>> Nesne araniyor")
        start_time = time.time()

    with detected_obj_lock:
        obj = detected_obj["cls"]

    if obj == None:
        start_time = time.time()
        while not stop_event.is_set() and time.time() - start_time <= 0.2 and obj == None:
            with detected_obj_lock:
                obj = detected_obj["cls"]
            
            time.sleep(0.01)

    #? Hedefi ortalama
    if obj != None and obj == target_cls:
        print(f"{DRONE_ID}>> {obj} algilandi hedef ortalaniyor")
        centered, current_servo_pwm = go_to_obj(vehicle=vehicle, DRONE_ID=DRONE_ID, orta_orani=orta_orani, gimbal_channel=gimbal_channel, gimbal_angles=gimbal_angles, servo_pwm=current_servo_pwm, fov=fov, target_cls=target_cls, detected_obj=detected_obj, detected_obj_lock=detected_obj_lock, stop_event=stop_event)

        if centered:
            print(f"{DRONE_ID}>> Yuk birakiliyor")
            vehicle.set_servo(channel=config["YUK"]["channel"], pwm=config["YUK"]["acik"], drone_id=DRONE_ID)
            
            start_time = time.time()
            while not stop_event.is_set() and time.time() - start_time < 2:
                time.sleep(0.05)

            vehicle.set_servo(channel=config["YUK"]["channel"], pwm=config["YUK"]["kapali"], drone_id=DRONE_ID)

            start_time = time.time()
            while not stop_event.is_set() and time.time() - start_time < 2:
                time.sleep(0.05)
            
            print(f"{DRONE_ID}>> Yuk birakildi kalkis konumuna donuyor")
            break

        #? Taramaya devam etme
        else:
            print(f"{DRONE_ID}>> Hedef {target_cls} ortalanamadi tekrar taraniyor")
            servo_pwm = 0
            current_servo_pwm = config["GIMBAL"]["pwms"][servo_pwm]
            vehicle.set_servo(channel=config["GIMBAL"]["channel"], pwm=current_servo_pwm, drone_id=DRONE_ID)
            vehicle.turn_around(default_speed=15, drone_id=DRONE_ID)
    
    if (obj == None or obj != target_cls) and vehicle.yaw_speed(drone_id=DRONE_ID) < 0.02:
        if servo_pwm + 1 < len(config["GIMBAL"]["pwms"]):
            servo_pwm += 1
        else:
            print(f"{DRONE_ID}>> Hedef bulunamadi kalkisa donuyor")
            break
        current_servo_pwm = config["GIMBAL"]["pwms"][servo_pwm]
        vehicle.set_servo(channel=config["GIMBAL"]["channel"], pwm=current_servo_pwm, drone_id=DRONE_ID)
        vehicle.turn_around(default_speed=15, drone_id=DRONE_ID)

        start_time = time.time()
        while time.time() - start_time < 1.5 and not stop_event.is_set():
            time.sleep(0.05)
    
    time.sleep(0.05)

go_home(stop_event=stop_event, vehicle=vehicle, home_pos=home_pos, DRONE_ID=DRONE_ID)
print(f"{DRONE_ID}>> Gorevini tamamladi")