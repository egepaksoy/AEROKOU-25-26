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


def fly_square_mission(vehicle, drone_id, points, altitude):
    if len(points) != 4:
        print(f"ERROR!!!! SQUARE MISSION REQUIRES EXACTLY 4 POINTS, Got {len(points)}.")
        return False

    print(f"{drone_id}>> Starting Fly square mission")
    print(f"{drone_id}>> Points: {len(points)} waypoints.")
    print(f"{drone_id}>> Altitude: {altitude}")


    # Buradaki idx ve enumerate'deki amacımız liste sıralamasında 0 değil 1 den başlaması.
    # idx de burada index anlamına kullanılıyor.
    for point in points:  # points olmalı, point değil
        print(f"\n{drone_id}>> Flying to Point: {point}")
        vehicle.go_to(loc=point, alt=altitude, drone_id=drone_id)
        
        while True:
            if vehicle.on_location(loc=point, sapma=1.5, drone_id=DRONE_ID):
                break

    print(f"{drone_id}>> Square Mission Completed.")

    return True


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


if not MISSION_ENABLED:
    print("ERROR: Square Mission Is Not Available For This Config.")
    sys.exit(1)

if len(WAYPOINTS) != 4:
    print(f"ERROR: Square mission requires 4 points, got {len(WAYPOINTS)}")
    sys.exit(1)

try:
    # arm ve takeoff
    print(f"\n{DRONE_ID}>> SETTING MODE GUIDED.")
    vehicle.set_mode(mode="GUIDED", drone_id=DRONE_ID)

    print(f"{DRONE_ID}>> ARMING...")
    vehicle.arm_disarm(arm=True, drone_id=DRONE_ID)

    print(f"{DRONE_ID}>> Taking off to {ALT}m...")
    vehicle.takeoff(ALT, drone_id=DRONE_ID)

    # homepos çekme
    home_pos = vehicle.get_pos(drone_id=DRONE_ID)
    print(f"{DRONE_ID}>> Takeoff completed.")
    print(f"{DRONE_ID}>> Home Position: {home_pos}")

    time.sleep(3)
    
    # Kare görevini çalıştır
    basari = fly_square_mission(vehicle, DRONE_ID, WAYPOINTS, ALT)

    if not basari:
        print(f"{DRONE_ID}>> Mission Failed.")
        raise Exception("Square mission failed")

    # Geri dönüş
    if GERI_DON:
        print(f"\n{DRONE_ID}>> Returning Home Position: {home_pos}")
        vehicle.go_to(loc=home_pos, alt=ALT, drone_id=DRONE_ID)

        start_time = time.time()
        while True:
            if time.time() - start_time > 5:
                print(f"{DRONE_ID}>> Returning Home Position...")
                start_time = time.time()

            if vehicle.on_location(loc=home_pos, sapma=1.5, drone_id=DRONE_ID):
                print(f"{DRONE_ID}>> Drone Came to Home Position: {home_pos}")
                break

    else:
        print(f"{DRONE_ID}>> Return Home Disabled. Landing at Last Waypoint.")

    # İniş
    print(f"\n{DRONE_ID}>> Landing...")
    vehicle.set_mode(mode="LAND", drone_id=DRONE_ID)


    print("=== MISSION COMPLETED SUCCESSFULLY ===")



except KeyboardInterrupt:
    print("!!! Keyboard Interrupt - Activating Failsafe !!!")
    failsafe(vehicle)

except Exception as e:
    print("!!! Error Occurred - Activating Failsafe !!!")
    print(f"Error: {e}")
    failsafe(vehicle)

finally:
    print(f"{DRONE_ID}>> DISARMING AND CLOSING THE CONNECTION...")
    vehicle.vehicle.close()
    print("Connection Closed.")