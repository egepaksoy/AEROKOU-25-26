import cv2
import socket
import numpy as np
import struct
from ultralytics import YOLO
import sys

TERS = False

model = YOLO("../models/ates_post.pt")

print("Goruntu bekleniyor")

BUFFER_SIZE = 65536
HEADER_FMT = '<LHB'
HEADER_SIZE = struct.calcsize(HEADER_FMT)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
ip = "0.0.0.0"
if len(sys.argv) != 2:
    port = 9999
else:
    port = int(sys.argv[1])

sock.bind((ip, port))

buffers = {}  # {frame_id: {chunk_id: bytes, …}, …}
expected_counts = {}  # {frame_id: total_chunks, …}

class_name = None

try:
    while True:
        packet, _ = sock.recvfrom(BUFFER_SIZE)
        frame_id, chunk_id, is_last = struct.unpack(HEADER_FMT, packet[:HEADER_SIZE])
        chunk_data = packet[HEADER_SIZE:]
        
        # Kaydet
        if frame_id not in buffers:
            buffers[frame_id] = {}
        buffers[frame_id][chunk_id] = chunk_data
        
        # Toplam parça sayısını son pakette işaretle
        if is_last:
            expected_counts[frame_id] = chunk_id + 1

        # Hepsi geldiyse işle
        if frame_id in expected_counts and len(buffers[frame_id]) == expected_counts[frame_id]:
            # Birleştir
            data = b''.join(buffers[frame_id][i] for i in range(expected_counts[frame_id]))
            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            
            if frame is not None:
                if TERS:
                    frame = cv2.flip(frame, -1)
                screen_res = (frame.shape[:2][1], frame.shape[:2][0])

                results = model(frame, verbose=False)
                for r in results:
                    boxes = r.boxes
                    for box in boxes:
                        if box.conf[0] < 0.75:
                            continue
                        # Sınırlayıcı kutu koordinatlarını al
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        obj_center = ((x1+x2) / 2, (y1+y2) / 2)

                        # Sınıf ve güven skorunu al
                        cls = int(box.cls[0].item())
                        conf = box.conf[0].item()

                        # Sınıf adını al
                        class_name = model.names[cls]

                        # Bilgileri ekrana yazdır
                        print(f"Algilanan hedef>> {class_name}, Güven: {conf:.2f}")

                        # Nesneyi çerçeve içine al ve etiketle
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(frame, f"{class_name} {conf:.2f}", (int(x1), int(y1 - 10)), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                        
                cv2.imshow(f"{port} portundan canli goruntu", frame)

            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

except KeyboardInterrupt:
    print("Exiting")

except Exception as e:
    print(e)

finally:
    # Temizlik
    if frame_id in buffers:
        del buffers[frame_id]
    if frame_id in expected_counts:
        del expected_counts[frame_id]