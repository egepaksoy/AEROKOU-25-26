import sys
sys.path.append('../pymavlink_custom')
from pymavlink_custom.pymavlink_custom import Vehicle
import json
import time


conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"], on_flight=False)

DRONE_ID = conf_file["DRONE"]["id"]
if DRONE_ID not in range(1, 5) or DRONE_ID not in vehicle.drone_ids:
    DRONE_ID = vehicle.drone_id

MODE = conf_file["DRONE"]["acil-mode"]

try:
    vehicle.set_mode(mode=MODE, drone_id=DRONE_ID)
    time.sleep(1)
    vehicle.set_mode(mode=MODE)
    time.sleep(1)
    for drone_id in vehicle.drone_ids:
        vehicle.set_mode(mode=MODE, drone_id=drone_id)
        time.sleep(0.5)

except Exception as e:
    print(e)

finally:
    vehicle.vehicle.close()


