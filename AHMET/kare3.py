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


conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"])

DRONE_CONF = conf_file["DRONE"]
waypoints = DRONE_CONF["square_mission"]["points"]
ALT = DRONE_CONF["alt"]

try:
    vehicle.set_mode(mode="GUIDED")
    time.sleep(0.5)
    vehicle.arm_disarm(arm=True)

    vehicle.takeoff(alt=ALT)

    home_pos = vehicle.get_pos()

    i = 1
    for waypoint in waypoints:
        vehicle.go_to(loc=waypoint, alt=ALT)

        while not vehicle.on_location(loc=waypoint, sapma=1.5):
            pass
        print(f"Drone {i}/{len(waypoints)} waypoint'e ulasti")
        i+= 1
        time.sleep(1)
    
    vehicle.go_to(loc=home_pos, alt=ALT)

    while not vehicle.on_location(loc=home_pos, sapma=1):
        pass
    
    vehicle.set_mode(mode="LAND")
    time.sleep(1)

except KeyboardInterrupt:
    failsafe(vehicle)

except Exception as e:
    print(e)
    failsafe(vehicle)

finally:
    print("Gorev bitti")
    vehicle.vehicle.close()