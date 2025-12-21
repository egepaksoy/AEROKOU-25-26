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

    print(f"Dronlar {vehicle.drone_ids} Got Failsafe")


# Konfigüre Etme
conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"])

# Drone konfigrasyonu
DRONE_CONF = conf_file["DRONE"]
DRONE_ID = DRONE_CONF["id"]
ALT = DRONE_CONF["alt"]
DRONE_NAME = DRONE_CONF.get("name", "Unknown")

# Kare görev için özel konfigrasyonlar.
SQUARE_CONF = DRONE_CONF.get("square_mission", {})
MISSION_ENABLED = SQUARE_CONF.get("enabled", False)
WAYPOINTS = SQUARE_CONF.get("points", [])
GERI_DON = DRONE_CONF.get("geri_don", False)


# GÖREV BİLGİLERİ
print(f"=== Square Mission: {DRONE_NAME} ===")
print(f"Mission Enabled: {MISSION_ENABLED}")
print(f"Altitude: {ALT}m")
print(f"Got {len(WAYPOINTS)} Waypoints")
print(f"Return Home: {GERI_DON}")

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


    if MISSION_ENABLED:
        print(f"{DRONE_ID}>> Starting...")

        for p in WAYPOINTS:
            vehicle.go_to(loc=p, alt=ALT)
            time.sleep(2)
            while not vehicle.on_location(loc=p):
                pass
            
        print(f"{DRONE_ID}>> Completed.")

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
                time.sleep(4)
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
