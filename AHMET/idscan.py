import json
import sys
sys.path.append('../pymavlink_custom')
from pymavlink_custom import Vehicle
import time

vehicle=Vehicle("COM16")

try:
    start_time = 0
    while True:
        if time.time() - start_time >= 2:
            for drone_id in vehicle.drone_ids:
                print(f"{drone_id}>> {vehicle.get_pos(drone_id=drone_id)}")
            start_time = time.time()

except KeyboardInterrupt:
    print("Exiting..")

finally:
    vehicle.vehicle.close()