{
  "version": 1,
  "author": "Dhananjaya Acharya Official",
  "editor": "wokwi",
  "parts": [
    { "type": "board-esp32-devkit-c-v4", "id": "esp", "top": 0, "left": -4.76, "attrs": {} },
    {
      "type": "wokwi-pushbutton",
      "id": "btn1",
      "top": 35,
      "left": -134.4,
      "attrs": { "color": "green", "xray": "1" }
    }
  ],
  "connections": [
    [ "esp:TX", "$serialMonitor:RX", "", [] ],
    [ "esp:RX", "$serialMonitor:TX", "", [] ],
    [ "btn1:1.r", "esp:GND.2", "green", [ "v-57.6", "h0.2", "v38.4", "h163.2" ] ],
    [ "btn1:2.l", "esp:18", "green", [ "h0" ] ]
  ],
  "dependencies": {}
}