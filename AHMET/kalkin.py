import json
import sys
sys.path.append('../pymavlink_custom')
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
    print(f"{DRONE_ID}>>Got takeoff")

    vehicle.set_mode(mode="LAND",drone_id=DRONE_ID)
    print(f"{DRONE_ID}>>Got land.")

    print("Mission Completed.")

except KeyboardInterrupt:
    print("Exiting..")
    failsafe(vehicle)

finally:
    vehicle.vehicle.close()