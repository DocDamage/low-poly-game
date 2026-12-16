extends RefCounted
# Blender hardpoints: length, half track, radius, axles, top m/s, roof, paint.
const DATA={
 "Saloon": [
  4.34,
  0.846,
  0.345,
  [
   1.32,
   -1.32
  ],
  32,
  1.44,
  "288080"
 ],
 "Touring": [
  4.34,
  0.846,
  0.345,
  [
   1.32,
   -1.32
  ],
  30,
  1.44,
  "c09844"
 ],
 "Sprint": [
  4.34,
  0.846,
  0.345,
  [
   1.32,
   -1.32
  ],
  41,
  1.44,
  "bc3924"
 ],
 "Pip": [
  3.12,
  0.7651797101449276,
  0.289,
  [
   1.03,
   -1
  ],
  28,
  1.54,
  "f59b39"
 ],
 "Estate": [
  4.91,
  0.8903768115942028,
  0.35,
  [
   1.52,
   -1.51
  ],
  34,
  1.56,
  "689b79"
 ],
 "Harrier": [
  4.82,
  0.9359101449275362,
  0.373,
  [
   1.51,
   -1.44
  ],
  43,
  1.36,
  "944bb2"
 ],
 "Solstice": [
  3.97,
  0.8507652173913043,
  0.318,
  [
   1.26,
   -1.25
  ],
  39,
  1.23,
  "248ee1"
 ],
 "Belmont": [
  5.31,
  0.9448579710144926,
  0.367,
  [
   1.69,
   -1.64
  ],
  31,
  1.52,
  "d5697a"
 ],
 "Vertex": [
  4.43,
  0.9807536231884058,
  0.355,
  [
   1.4,
   -1.32
  ],
  58,
  1.131,
  "f6901f"
 ],
 "Comet": [
  4.67,
  0.982313043478261,
  0.381,
  [
   1.46,
   -1.5
  ],
  63,
  1.224,
  "dc2733"
 ],
 "Rally": [
  4.06,
  0.8756231884057972,
  0.34,
  [
   1.31,
   -1.28
  ],
  46,
  1.447,
  "2750b0"
 ],
 "Mesa": [
  4.04,
  0.9156,
  0.414,
  [
   1.32,
   -1.28
  ],
  27,
  1.914,
  "879146"
 ],
 "Ridgeline": [
  5.15,
  0.9642492753623189,
  0.412,
  [
   1.65,
   -1.58
  ],
  33,
  1.932,
  "325264"
 ],
 "Shuttle": [
  4.83,
  0.9289739130434782,
  0.342,
  [
   1.51,
   -1.56
  ],
  28,
  1.87,
  "b2c4d5"
 ],
 "Ranch": [
  5.13,
  0.9667420289855073,
  0.392,
  [
   1.61,
   -1.64
  ],
  31,
  1.815,
  "b35733"
 ],
 "Summit": [
  5.94,
  1.0150811594202898,
  0.431,
  [
   1.93,
   -1.87
  ],
  30,
  2.034,
  "345780"
 ],
 "Patrol": [
  4.98,
  0.9202608695652175,
  0.375,
  [
   1.58,
   -1.54
  ],
  48,
  1.51,
  "192130"
 ],
 "Taxi": [
  4.72,
  0.8877014492753623,
  0.349,
  [
   1.49,
   -1.48
  ],
  32,
  1.639,
  "ffb118"
 ],
 "Courier": [
  5.66,
  0.9718608695652173,
  0.444,
  [
   1.88,
   -1.75
  ],
  27,
  2.52,
  "199995"
 ],
 "Parcel": [
  6.92,
  1.030095652173913,
  0.471,
  [
   2.39,
   -2.08
  ],
  25,
  2.59,
  "2c53b4"
 ],
 "Frost": [
  7.55,
  1.0562,
  0.483,
  [
   2.65,
   -2.32
  ],
  24,
  2.48,
  "99ddeb"
 ],
 "Recovery": [
  7.68,
  1.0523159420289856,
  0.458,
  [
   2.68,
   -2.37
  ],
  25,
  2.435,
  "ee9d22"
 ],
 "Medic": [
  6.37,
  0.9729130434782609,
  0.45,
  [
   2.11,
   -1.92
  ],
  35,
  2.151,
  "eeeeeb"
 ],
 "Engine": [
  8.17,
  1.0964608695652176,
  0.513,
  [
   2.72,
   -1.86,
   -3
  ],
  27,
  2.541,
  "d92325"
 ],
 "Hauler": [
  5.98,
  1.068655072463768,
  0.497,
  [
   1.87,
   -0.89,
   -2.05
  ],
  29,
  2.92,
  "5b3062"
 ],
 "Interstate": [
  14.26,
  1.0868115942028984,
  0.515,
  [
   6.01,
   3.5,
   2.31,
   -4.9,
   -6.09
  ],
  23,
  3.36,
  "25509a"
 ],
 "Flare": [
  4.58,
  0.9471304347826086,
  0.36,
  [
   1.44,
   -1.4
  ],
  51,
  1.34,
  "e65320"
 ],
 "Ion": [
  4.95,
  0.9238840579710146,
  0.37,
  [
   1.64,
   -1.59
  ],
  54,
  1.42,
  "57cdd4"
 ],
 "Surf": [
  4.62,
  0.8907014492753622,
  0.349,
  [
   1.47,
   -1.38
  ],
  33,
  1.58,
  "f07b60"
 ],
 "Regent": [
  6.73,
  0.9438840579710146,
  0.37,
  [
   2.31,
   -2.28
  ],
  36,
  1.58,
  "252435"
 ],
 "Canyon": [
  5.42,
  1.0331072463768116,
  0.434,
  [
   1.79,
   -1.79
  ],
  41,
  1.94,
  "efa024"
 ],
 "Interceptor": [
  4.55,
  0.9971304347826087,
  0.36,
  [
   1.38,
   -1.36
  ],
  62,
  1.26,
  "182034"
 ],
 "Marshal": [
  5.26,
  0.9686260869565217,
  0.417,
  [
   1.69,
   -1.66
  ],
  42,
  1.99,
  "385438"
 ],
 "Ranger": [
  5.76,
  1.0040811594202899,
  0.431,
  [
   1.82,
   -1.78
  ],
  39,
  2.02,
  "203455"
 ],
 "Kestrel": [
  4.13,
  0.8668695652173914,
  0.33,
  [
   1.29,
   -1.24
  ],
  44,
  1.59,
  "2154a9"
 ],
 "Quake": [
  5.61,
  1.52,
  0.88,
  [
   1.91,
   -1.87
  ],
  37,
  3.3,
  "d82929"
 ],
 "Mayhem": [
  5.33,
  1.52,
  0.88,
  [
   1.81,
   -1.76
  ],
  43,
  2.98,
  "862bc4"
 ],
 "Ruckus": [
  5.39,
  1.52,
  0.88,
  [
   1.84,
   -1.8
  ],
  33,
  3.54,
  "31988c"
 ],
 "Metro": [
  8.84,
  1.0881739130434782,
  0.48,
  [
   3.14,
   -2.86
  ],
  22,
  2.94,
  "188ab6"
 ],
 "Cascade": [
  8.22,
  1.0684347826086955,
  0.51,
  [
   2.98,
   -1.88,
   -3.08
  ],
  24,
  2.73,
  "2976a6"
 ],
 "Granite": [
  7.26,
  1.0990202898550725,
  0.539,
  [
   2.46,
   -1.51,
   -2.67
  ],
  22,
  2.71,
  "ca6125"
 ],
 "Atlas": [
  7.88,
  1.0819420289855073,
  0.53,
  [
   2.84,
   -1.61,
   -2.81
  ],
  23,
  2.61,
  "da4225"
 ],
 "Grove": [
  9.42,
  1.0690840579710144,
  0.508,
  [
   3.55,
   -2.53,
   -3.72
  ],
  25,
  2.83,
  "387555"
 ],
 "Foundry": [
  8.01,
  1.1051884057971015,
  0.52,
  [
   2.94,
   -1.64,
   -2.82
  ],
  21,
  2.68,
  "479453"
 ],
 "Belle": [
  1.7639999999999998,
  0,
  0.333,
  [
   0.608,
   -0.49
  ],
  9,
  1.917,
  "48c4a4"
 ],
 "Peak": [
  1.862,
  0,
  0.36,
  [
   0.68,
   -0.462
  ],
  12,
  1.9300000000000002,
  "f49b19"
 ],
 "Velour": [
  1.713,
  0,
  0.341,
  [
   0.588,
   -0.443
  ],
  16,
  1.958,
  "e63843"
 ],
 "Kicker": [
  1.445,
  0,
  0.261,
  [
   0.53,
   -0.393
  ],
  10,
  1.791,
  "9256db"
 ],
 "Vector": [
  2.066,
  0,
  0.317,
  [
   0.752,
   -0.68
  ],
  65,
  1.81,
  "da222c"
 ],
 "Badge": [
  2.199,
  0,
  0.337,
  [
   0.794,
   -0.731
  ],
  52,
  1.833,
  "21385b"
 ],
 "Nomad": [
  2.367,
  0,
  0.348,
  [
   0.927,
   -0.744
  ],
  39,
  1.741,
  "7a3628"
 ],
 "Talon": [
  2.149,
  0,
  0.351,
  [
   0.811,
   -0.636
  ],
  34,
  1.9180000000000001,
  "8bdc2f"
 ],
 "Zip": [
  1.153,
  0,
  0.113,
  [
   0.451,
   -0.476
  ],
  7,
  1.96,
  "3bdac1"
 ],
 "Volt": [
  1.379,
  0,
  0.153,
  [
   0.51,
   -0.563
  ],
  12,
  1.96,
  "ff7733"
 ],
 "Marten": [
  4.25,
  0.951,
  0.429,
  [
   1.41,
   -1.36
  ],
  39,
  1.8479999999999999,
  "707951"
 ],
 "Dingo": [
  3.82,
  1.017,
  0.478,
  [
   1.32,
   -1.29
  ],
  44,
  1.946,
  "c09d63"
 ],
 "Oryx": [
  5.02,
  1.0959999999999999,
  0.483,
  [
   1.67,
   -1.69
  ],
  46,
  1.956,
  "414e56"
 ],
 "Bison": [
  7.11,
  1.276,
  0.594,
  [
   2.53,
   0.82,
   -0.82,
   -2.53
  ],
  28,
  2.578,
  "586644"
 ],
 "Beacon": [
  6.58,
  1.21,
  0.531,
  [
   2.24,
   -0.87,
   -2.21
  ],
  29,
  2.452,
  "4b675e"
 ],
 "Cedar": [
  5.99,
  1.156,
  0.51,
  [
   1.94,
   -1.99
  ],
  36,
  2.41,
  "d3cfb3"
 ],
 "Badger": [
  5.67,
  1.1059999999999999,
  0.497,
  [
   1.84,
   -1.86
  ],
  31,
  2.384,
  "8b764e"
 ],
 "Mammoth": [
  7.92,
  1.196,
  0.573,
  [
   2.87,
   -1.49,
   -2.89
  ],
  26,
  2.5359999999999996,
  "635d43"
 ],
 "Torrent": [
  8.34,
  1.206,
  0.549,
  [
   3.02,
   -1.61,
   -3.04
  ],
  25,
  2.488,
  "52706d"
 ],
 "Viaduct": [
  9.81,
  1.256,
  0.602,
  [
   3.72,
   2.34,
   -2.34,
   -3.72
  ],
  22,
  2.594,
  "776947"
 ],
 "Pioneer": [
  7.51,
  1.186,
  0.563,
  [
   2.57,
   -1.21,
   -2.56
  ],
  24,
  2.516,
  "a4773b"
 ],
 "SummitLink": [
  7.95,
  1.196,
  0.549,
  [
   2.91,
   -1.57,
   -2.9
  ],
  27,
  2.488,
  "52625c"
 ]
}
const TYPES={
 "Saloon": "Sedan",
 "Touring": "Hatchback",
 "Sprint": "Coupe",
 "Pip": "City car",
 "Estate": "Wagon",
 "Harrier": "Muscle car",
 "Solstice": "Roadster",
 "Belmont": "Classic",
 "Vertex": "Supercar",
 "Comet": "Hypercar",
 "Rally": "Sport hatch",
 "Mesa": "Off-road",
 "Ridgeline": "SUV",
 "Shuttle": "Minivan",
 "Ranch": "Pickup",
 "Summit": "Crew cab",
 "Patrol": "Police cruiser",
 "Taxi": "City cab",
 "Courier": "Delivery van",
 "Parcel": "Box truck",
 "Frost": "Refrigerated truck",
 "Recovery": "Tow truck",
 "Medic": "Ambulance",
 "Engine": "Fire engine",
 "Hauler": "Road tractor",
 "Interstate": "Tractor-trailer",
 "Flare": "Street V8",
 "Ion": "EV fastback",
 "Surf": "Beach wagon",
 "Regent": "Limousine",
 "Canyon": "Baja pickup",
 "Interceptor": "Police pursuit",
 "Marshal": "Sheriff SUV",
 "Ranger": "Police pickup",
 "Kestrel": "Police compact",
 "Quake": "Monster pickup",
 "Mayhem": "Monster coupe",
 "Ruckus": "Monster van",
 "Metro": "City bus",
 "Cascade": "Tanker",
 "Granite": "Dump truck",
 "Atlas": "Mixer truck",
 "Grove": "Logging truck",
 "Foundry": "Refuse truck",
 "Belle": "City bicycle",
 "Peak": "MTB bicycle",
 "Velour": "Road bicycle",
 "Kicker": "BMX bicycle",
 "Vector": "Sport bike",
 "Badge": "Police bike",
 "Nomad": "Cruiser",
 "Talon": "Dirt bike",
 "Zip": "E-scooter",
 "Volt": "E-scooter",
 "Marten": "Scout 4x4",
 "Dingo": "Desert buggy",
 "Oryx": "Fast response",
 "Bison": "Troop carrier",
 "Beacon": "Mobile command",
 "Cedar": "Field ambulance",
 "Badger": "Field shelter",
 "Mammoth": "Cargo 6x6",
 "Torrent": "Water tender",
 "Viaduct": "Bridge transport",
 "Pioneer": "Recovery crane",
 "SummitLink": "Relay truck"
}
const WHEELS={
 "Saloon": "Wheel",
 "Touring": "Wheel",
 "Sprint": "Wheel",
 "Pip": "Wheel",
 "Estate": "Wheel",
 "Harrier": "Wheel",
 "Solstice": "Wheel",
 "Belmont": "Wheel",
 "Vertex": "Wheel",
 "Comet": "Wheel",
 "Rally": "Wheel",
 "Mesa": "Wheel",
 "Ridgeline": "Wheel",
 "Shuttle": "Wheel",
 "Ranch": "Wheel",
 "Summit": "Wheel",
 "Patrol": "Wheel",
 "Taxi": "Wheel",
 "Courier": "Wheel",
 "Parcel": "Wheel",
 "Frost": "Wheel",
 "Recovery": "Wheel",
 "Medic": "Wheel",
 "Engine": "Wheel",
 "Hauler": "Wheel",
 "Interstate": "Wheel",
 "Flare": "Wheel",
 "Ion": "Wheel",
 "Surf": "Wheel",
 "Regent": "Wheel",
 "Canyon": "Wheel",
 "Interceptor": "Wheel",
 "Marshal": "Wheel",
 "Ranger": "Wheel",
 "Kestrel": "Wheel",
 "Quake": "Mud",
 "Mayhem": "Mud",
 "Ruckus": "Mud",
 "Metro": "Wheel",
 "Cascade": "Wheel",
 "Granite": "Wheel",
 "Atlas": "Wheel",
 "Grove": "Wheel",
 "Foundry": "Wheel",
 "Belle": "Spokes",
 "Peak": "Spokes",
 "Velour": "Spokes",
 "Kicker": "Spokes",
 "Vector": "Disc",
 "Badge": "Disc",
 "Nomad": "Disc",
 "Talon": "Disc",
 "Zip": "Roller",
 "Volt": "Roller",
 "Marten": "Wheel",
 "Dingo": "Wheel",
 "Oryx": "Wheel",
 "Bison": "Wheel",
 "Beacon": "Wheel",
 "Cedar": "Wheel",
 "Badger": "Wheel",
 "Mammoth": "Wheel",
 "Torrent": "Wheel",
 "Viaduct": "Wheel",
 "Pioneer": "Wheel",
 "SummitLink": "Wheel"
}
