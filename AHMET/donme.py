import json
import time
import sys
sys.path.append("../pymavlink_custom")
from pymavlink_custom import Vehicle
import threading



def failsafe(vehicle):
    def failsafe_drone_id(vehicle, drone_id):
        print(f"{drone_id}>> Failsafe alıyor")
        vehicle.set_mode(mode="RTL", drone_id=drone_id)

    threads = []
    for d_id in vehicle.drone_ids:
        thrd = threading.Thread(target=failsafe_drone_id, args=(vehicle, d_id))
        thrd.start()
        threads.append(thrd)

    for t in threads:
        t.join()

    print(f"Dronlar {vehicle.drone_ids} Failsafe aldi")



def rotate_360(vehicle, drone_id, rotation_speed=10,  direction=None):



    #dönme süresini hesaplamayı sağlayan kod.
    donus_sure= 360 / rotation_speed

    #sapma açısı girme, relative=Mutlak(absolute) büyüklüğü almanı sağlar. Direction dönüş yönünün saat yönü olduğunu belirtir. Drone 360 derece döner.
    vehicle.turn_around(default_speed=rotation_speed, drone_id=drone_id)

    print(f"{drone_id}>> Rotating 360 Degrees ( donus_sure: {donus_sure:.1f} seconds... )") #1f burada digit belirliyor.

    #dönmenin bitmesini beklemek için kod.
    start_time=time.time()
    while time.time() - start_time < donus_sure:
        gecen_sure = time.time() - start_time
        kalan_sure = donus_sure - gecen_sure

        if (int(gecen_sure) % 3 == 0 and int(kalan_sure) <= 0 ):
            print(f"{drone_id}>> 360 Degree Rotation Completed.")
            break
        time.sleep(2)

    time.sleep(5)


# Konfigre Etme
conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"])

# Drone konfigrasyonu
DRONE_CONF = conf_file["DRONE"]
DRONE_ID = DRONE_CONF["id"]
ALT = DRONE_CONF["alt"]
LOC = DRONE_CONF["rotation_mission"]["target_location"]
DRONE_NAME = DRONE_CONF.get("name", "Unknown")
GERI_DON = DRONE_CONF.get("geri_don", False)

# dönüş konfigrasyonu
ROTATION_CONF = DRONE_CONF.get("rotation_mission", {})
ROTATION_CONF = ROTATION_CONF.get("rotation", {})
ROTATION_ENABLED = ROTATION_CONF.get("enabled", False)
ROTATION_SPEED = ROTATION_CONF.get("speed", 5)
ROTATION_DIRECTION = ROTATION_CONF.get("direction", 1)

print(f"Uçuş Başlıyor:{DRONE_NAME}")
print(f"Hedef Konumu: {LOC}")
print(f"Yükseklik: {ALT}m ")
print(f"Dönüş:{ROTATION_ENABLED}")

if ROTATION_ENABLED:
    print(f"Rotation Speed: {ROTATION_SPEED} m/s")
    print(f"Rotation Direction: {'Clockwise' if ROTATION_DIRECTION == 1 else 'Counterclockwise'}")

#takeoff ve go to için yazılmış kodlar.
try:

    print(f"{DRONE_ID}>> Setting Mode Guided...")
    vehicle.set_mode(mode="GUIDED", drone_id=DRONE_ID)

    print(f"{DRONE_ID}>> Arming...")
    vehicle.arm_disarm(arm=True, drone_id=DRONE_ID)

    print(f"{DRONE_ID}>> Takin Off To {ALT}m ...")
    vehicle.takeoff(ALT, drone_id=DRONE_ID)

    home_pos = vehicle.get_pos(drone_id=DRONE_ID)
    print(f"Takeoff Completed. Home position:{home_pos}")

    print(f"{DRONE_ID}>> Going To Target Location...")
    vehicle.go_to(loc=LOC, alt=ALT ,drone_id=DRONE_ID)

    start_time=time.time()
    while True:
        if time.time() - start_time > 5:
            print(f"{DRONE_ID}>> Flight continues...")
            start_time = time.time()

        if vehicle.on_location(loc=LOC, drone_id=DRONE_ID):
            print(f"{DRONE_ID}>> Target location reached!")
            break

    if ROTATION_ENABLED:
        print(f"{DRONE_ID}>> Starting Rotation Sequence...")
        rotate_360(vehicle,drone_id=DRONE_ID,rotation_speed=ROTATION_SPEED,direction=ROTATION_DIRECTION)
        print(f"{DRONE_ID}>> Rotation Sequence Completed.")

    else:
            print(f"{DRONE_ID}>> Rotation disabled. Skipping...")

    if GERI_DON:
        print(f"{DRONE_ID}>> Returning home position...")
        vehicle.go_to(loc=home_pos, alt=ALT, drone_id=DRONE_ID)

        start_time=time.time()
        while True:
            if time.time() - start_time > 5:
                print(f"{DRONE_ID}>> Returning home position...")
                start_time = time.time()
            if vehicle.on_location(loc=home_pos, drone_id=DRONE_ID):
                print(f"{DRONE_ID}>> Drone Reached Home Pos.")
                vehicle.set_mode(mode="LAND", drone_id=DRONE_ID)

                break
    else:
        print(f"{DRONE_ID}>> Return to home disabled, landing at current position...")


        # Land the drone
        print(f"{DRONE_ID}>> Landing...")
        vehicle.set_mode(mode="LAND", drone_id=DRONE_ID)


        print(f"=== Mission Completed Successfully ===")



except KeyboardInterrupt:

    print("!!! Keyboard Interrupt - Activating Failsafe !!!")

    failsafe(vehicle)

except Exception as e:
            print(f"\n!!! Error Occurred - Activating Failsafe !!!")
            print(f"Error: {e}")
            failsafe(vehicle)

finally:
    print(f"{DRONE_ID}>> Disarming and closing connection...")
    vehicle.vehicle.close()
    print("Connection closed.")