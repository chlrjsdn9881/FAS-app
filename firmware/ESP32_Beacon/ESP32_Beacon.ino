#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

// ── 이 파일을 각 ESP32에 업로드할 때 아래 한 줄만 바꾸면 돼 ──
// NODE_ID: 1~10 중 해당 노드 번호
#define NODE_ID 8

// ── 노드 ID에 따라 자동으로 이름 설정 ────────────────────────
#if NODE_ID == 2
  #define DEVICE_NAME "EXTINGUISHER_01"
#elif NODE_ID == 3
  #define DEVICE_NAME "EXTINGUISHER_02"
#elif NODE_ID == 5
  #define DEVICE_NAME "EXIT_01"
#elif NODE_ID == 6
  #define DEVICE_NAME "EXTINGUISHER_03"
#elif NODE_ID == 7
  #define DEVICE_NAME "EXTINGUISHER_04"
#elif NODE_ID == 8
  #define DEVICE_NAME "EXTINGUISHER_05"
#elif NODE_ID == 9
  #define DEVICE_NAME "EXTINGUISHER_06"
#elif NODE_ID == 10
  #define DEVICE_NAME "EXTINGUISHER_07"
#else
  #define DEVICE_NAME "UNKNOWN_NODE"
#endif

// 모든 비콘 동일한 UUID (앱에서 이걸로 필터링)
#define SERVICE_UUID "12345678-1234-5678-1234-56789abcdef0"

BLEAdvertising *pAdvertising;

void setup() {
  Serial.begin(115200);
  Serial.print("Node ID: ");
  Serial.println(NODE_ID);
  Serial.print("Device Name: ");
  Serial.println(DEVICE_NAME);

  BLEDevice::init(DEVICE_NAME);
  BLEServer *pServer = BLEDevice::createServer();
  pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  pAdvertising->setMinPreferred(0x06);
  pAdvertising->setMinPreferred(0x12);
  BLEDevice::startAdvertising();

  Serial.println("Beacon Active!");
}

void loop() {
  delay(2000);
}
