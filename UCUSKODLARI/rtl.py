import sys
sys.path.append('../pymavlink_custom')
from pymavlink_custom import Vehicle
import json
import time


conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"], on_flight=False)

try:
    vehicle.set_mode(mode="RTL")
    time.sleep(1)
    vehicle.set_mode(mode="RTL")
    time.sleep(1)
    for drone_id in vehicle.drone_ids:
        vehicle.set_mode(mode="RTL", drone_id=drone_id)
        time.sleep(0.5)
    
    time.sleep(1)

except Exception as e:
    print(e)

finally:
    vehicle.vehicle.close()
