import json
import time
import sys
sys.path.append('../pymavlink_custom')
from pymavlink_custom.pymavlink_custom import Vehicle
import threading


def failsafe(vehicle, home_pos=None):
    def failsafe_drone_id(vehicle, drone_id, home_pos=None):
        if home_pos == None:
            print(f"{drone_id}>> Failsafe alıyor")
            vehicle.set_mode(mode="RTL", drone_id=drone_id)

        # guıdedli rtl
        else:
            print(f"{drone_id}>> Failsafe alıyor")
            vehicle.set_mode(mode="GUIDED", drone_id=drone_id)

            alt = vehicle.get_pos(drone_id=drone_id)[2]
            vehicle.go_to(loc=home_pos, alt=alt, drone_id=DRONE_ID)

            start_time = time.time()
            while True:
                if time.time() - start_time > 3:
                    print(f"{drone_id}>> RTL Alıyor...")
                    start_time = time.time()

                if vehicle.on_location(loc=home_pos, seq=0, sapma=1, drone_id=DRONE_ID):
                    print(f"{DRONE_ID}>> iniş gerçekleşiyor")
                    vehicle.set_mode(mode="LAND", drone_id=DRONE_ID)
                    break

    thraeds = []
    for d_id in vehicle.drone_ids:
        args = (vehicle, d_id)
        if home_pos != None:
            args = (vehicle, d_id, home_pos)

        thrd = threading.Thread(target=failsafe_drone_id, args=args)
        thrd.start()
        thraeds.append(thrd)


    for t in thraeds:
        t.join()

    print(f"{vehicle.drone_ids} id'li Drone(lar) Failsafe aldi")

conf_file = json.load(open("./config.json", "r"))
vehicle = Vehicle(conf_file["CONN-PORT"])

start_time = time.time()

DRONE_CONF = conf_file["DRONE"]

ALT = DRONE_CONF["alt"]
DRONE_ID = DRONE_CONF["id"] # drone id
if DRONE_ID not in range(1, 5) or DRONE_ID not in vehicle.drone_ids:
    DRONE_ID = vehicle.drone_id
LOC = DRONE_CONF["loc"]
GERI_DON = DRONE_CONF["geri-don"]

try:
    vehicle.set_mode(mode="GUIDED", drone_id=DRONE_ID)
    vehicle.arm_disarm(arm=True, drone_id=DRONE_ID)
    vehicle.takeoff(ALT, drone_id=DRONE_ID)
    home_pos = vehicle.get_pos(drone_id=DRONE_ID)
    print(f"{DRONE_ID}>> takeoff yaptı")

    vehicle.go_to(loc=LOC, alt=ALT, drone_id=DRONE_ID)
    print(f"{DRONE_ID}>> Hedefe ilerliyor")

    start_time = time.time()
    while True:
        if time.time() - start_time > 5:
            print(f"{DRONE_ID}>> ucus devam ediyor...")
            start_time = time.time()
        
        if vehicle.on_location(loc=LOC, seq=0, sapma=1, drone_id=DRONE_ID):
            print(f"{DRONE_ID}>> drone hedefe ulasti")
            break
    
    if GERI_DON:
        vehicle.go_to(loc=home_pos, alt=ALT, drone_id=DRONE_ID)
        print(f"{DRONE_ID}>> Kalkisa donuyor")

        start_time = time.time()
        while True:
            if time.time() - start_time > 5:
                print(f"{DRONE_ID}>> ucus devam ediyor...")
                start_time = time.time()
            
            if vehicle.on_location(loc=home_pos, seq=0, sapma=1, drone_id=DRONE_ID):
                print(f"{DRONE_ID}>> drone kalkisa dondu")
                break

    vehicle.set_mode(mode="LAND", drone_id=DRONE_ID)
    time.sleep(2)
    
    print("Görev tamamlandı")

except KeyboardInterrupt:
    print("Exiting...")
    h_pos = None
    if "home_pos" in locals():
        h_pos = home_pos
    failsafe(vehicle, home_pos=h_pos)

except Exception as e:
    h_pos = None
    if "home_pos" in locals():
        h_pos = home_pos
    failsafe(vehicle, home_pos=h_pos)
    print(e)

finally:
    vehicle.vehicle.close()
