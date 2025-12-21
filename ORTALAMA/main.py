import sys, time, json, threading

sys.path.append("../pymavlink_custom")
from pymavlink_custom import Vehicle


def failsafe(vehicle: Vehicle, guided: bool=False):
    def failsafe_drone_id(vehicle: Vehicle, drone_id, guided: bool=False):
        if not guided:
            print(f"{drone_id}>> Failsafe alıyor")
            vehicle.set_mode(mode="RTL", drone_id=drone_id)

        # guıdedli rtl
        else:
            print(f"{drone_id}>> Failsafe alıyor")
            vehicle.set_mode(mode="GUIDED", drone_id=drone_id)

            alt = vehicle.get_pos(drone_id=drone_id)[2]
            home_pos = vehicle.get_home_pos(drone_id=drone_id)
            vehicle.go_to(loc=home_pos, alt=alt, drone_id=drone_id)

            start_time = time.time()
            while True:
                if time.time() - start_time > 3:
                    print(f"{drone_id}>> RTL Alıyor...")
                    start_time = time.time()

                if vehicle.on_location(loc=home_pos, seq=0, sapma=1, drone_id=drone_id):
                    print(f"{drone_id}>> iniş gerçekleşiyor")
                    vehicle.set_mode(mode="LAND", drone_id=drone_id)
                    break

    thraeds = []
    for drone_id in vehicle.drone_ids:
        args = (vehicle, drone_id, guided)

        thrd = threading.Thread(target=failsafe_drone_id, args=args)
        thrd.start()
        thraeds.append(thrd)

    for t in thraeds:
        t.join()

    print(f"{vehicle.drone_ids} id'li Drone(lar) Failsafe aldi")


vehicle = Vehicle("udp:172.22.160.1:14550")

try:
    vehicle.set_mode(mode="GUIDED")
    vehicle.arm_disarm()
    vehicle.takeoff(alt=5)

    vehicle.go_to(loc=(-35.36317017, 149.16515971), alt=5)

    while True:
        pass

except KeyboardInterrupt:
    failsafe(vehicle, guided=True)