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

    thraeds = []
    for d_id in vehicle.drone_ids:
        thrd = threading.Thread(target=failsafe_drone_id, args=(vehicle, d_id))
        thrd.start()
        thraeds.append(thrd)

    for t in thraeds:
        t.join()

    print(f"Dronlar {vehicle.drone_ids} Failsafe aldi")

conf_file=json.load(open("./conf.json","r"))
vehicle=Vehicle(conf_file["CONN-PORT"])
DRONE_CONF= conf_file["DRONE"]
ALT=DRONE_CONF["alt"]
DRONE_ID=DRONE_CONF["id"]
LOC=DRONE_CONF["loc"]

try:
    vehicle.set_mode(mode="GUIDED",drone_id=DRONE_ID)
    vehicle.arm_disarm(arm=True, drone_id=DRONE_ID)
    vehicle.takeoff(ALT,drone_id=DRONE_ID)
    home_pos=vehicle.get_pos(drone_id=DRONE_ID)
    print(f"{DRONE_ID}>>Got Takeoff.")

    vehicle.go_to(loc=LOC,alt=ALT,drone_id=DRONE_ID)
    print(f"{DRONE_ID}>>Drone Going To Target.")

    start_time=time.time()
    while True:
        if time.time()- start_time > 5 :
            print(f"{DRONE_ID}>>The Flight Continues...")
            start_time = time.time()

        if vehicle.on_location(loc=LOC,drone_id=DRONE_ID):
                print(f"{DRONE_ID}>>Drone Came To Target...")
                break


    vehicle.set_mode(mode="LAND",drone_id=DRONE_ID)
    print("Mission Completed.")

except KeyboardInterrupt:
    print("Exiting...")
    failsafe(vehicle)

except Exception as e:
    failsafe(vehicle)
    print(e)


finally:
    vehicle.vehicle.close()