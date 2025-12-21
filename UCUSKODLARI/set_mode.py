import sys
sys.path.append('../pymavlink_custom')
from pymavlink_custom import Vehicle
import json
import time


conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"], on_flight=False)

if len(sys.argv) != 2:
    print("Kod kullanımı: python ./set_mode.py <mode>")
    exit(1)

try:
    vehicle.set_mode(mode=sys.argv[1])
    time.sleep(1)

except Exception as e:
    print(e)

finally:
    vehicle.vehicle.close()
