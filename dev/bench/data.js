window.BENCHMARK_DATA = {
  "lastUpdate": 1798426487257,
  "repoUrl": "https://github.com/jack-laverty/arinc424",
  "entries": {
    "Benchmark": [
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "bef18334b4ca82933b78f08eb9597e6b1e14b965",
          "message": "benchmark only linux on main push",
          "timestamp": "2026-04-13T18:08:25+10:00",
          "tree_id": "4444d33ac7debb6ad9260b7d40d472ee4d08c8b9",
          "url": "https://github.com/jack-laverty/arinc424/commit/bef18334b4ca82933b78f08eb9597e6b1e14b965"
        },
        "date": 1776067744235,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_decode_airport_benchmark",
            "value": 1446.5927359714246,
            "unit": "iter/sec",
            "range": "stddev: 0.000017880792160419195",
            "extra": "mean: 691.2795668979176 usec\nrounds: 1009"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 98.4760671253661,
            "unit": "iter/sec",
            "range": "stddev: 0.00011201629859935269",
            "extra": "mean: 10.154751597938393 msec\nrounds: 97"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "cbf014dbb957c8fcfe2c1ed6feeb80f6337ad61e",
          "message": "tqdm to deps",
          "timestamp": "2026-04-13T19:51:59+10:00",
          "tree_id": "504f67537c1d52e8d04bfe06123011a192e626df",
          "url": "https://github.com/jack-laverty/arinc424/commit/cbf014dbb957c8fcfe2c1ed6feeb80f6337ad61e"
        },
        "date": 1776073960372,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_decode_airport_benchmark",
            "value": 3148338.182179905,
            "unit": "iter/sec",
            "range": "stddev: 1.7850380614839713e-7",
            "extra": "mean: 317.62788561284776 nsec\nrounds: 179598"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 801.2614419138056,
            "unit": "iter/sec",
            "range": "stddev: 0.00010532319968802071",
            "extra": "mean: 1.248032099999108 msec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "284b9c2cd7d30a358880a47f345222826f2349ce",
          "message": "todone",
          "timestamp": "2026-04-13T19:59:39+10:00",
          "tree_id": "96dca9108735756bb43f41e99493a16e544a9d3f",
          "url": "https://github.com/jack-laverty/arinc424/commit/284b9c2cd7d30a358880a47f345222826f2349ce"
        },
        "date": 1776074417303,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_decode_airport_benchmark",
            "value": 3860001.618182924,
            "unit": "iter/sec",
            "range": "stddev: 1.0044994871833259e-7",
            "extra": "mean: 259.0672489072025 nsec\nrounds: 71964"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 636.8696582563563,
            "unit": "iter/sec",
            "range": "stddev: 0.00008027759204833023",
            "extra": "mean: 1.5701799999984838 msec\nrounds: 9"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "c1b5da86c0db01c687c714c74cbeaae9db50e79a",
          "message": "more benchmarks",
          "timestamp": "2026-04-13T20:23:14+10:00",
          "tree_id": "5a87da965c49366049fcb035541adda58be06cce",
          "url": "https://github.com/jack-laverty/arinc424/commit/c1b5da86c0db01c687c714c74cbeaae9db50e79a"
        },
        "date": 1776076009020,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 140934.17621041476,
            "unit": "iter/sec",
            "range": "stddev: 0.00000207194920548048",
            "extra": "mean: 7.095511017192875 usec\nrounds: 17745"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 87406.96076258607,
            "unit": "iter/sec",
            "range": "stddev: 0.000001565045995064145",
            "extra": "mean: 11.440736427344616 usec\nrounds: 25124"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1142.0114018407896,
            "unit": "iter/sec",
            "range": "stddev: 0.00002900451782287786",
            "extra": "mean: 875.6480000008023 usec\nrounds: 48"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 644.9574421607111,
            "unit": "iter/sec",
            "range": "stddev: 0.00005886906808087646",
            "extra": "mean: 1.5504898999999739 msec\nrounds: 10"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.04003654545317591,
            "unit": "iter/sec",
            "range": "stddev: 0.13294795778187127",
            "extra": "mean: 24.977179940999996 sec\nrounds: 5"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "f8c65377e38551c15d6429658bdfde891af1c01c",
          "message": "its not fast",
          "timestamp": "2026-04-13T20:38:50+10:00",
          "tree_id": "a7887e65eb4fe8868f86a857867cd4331cf1be2b",
          "url": "https://github.com/jack-laverty/arinc424/commit/f8c65377e38551c15d6429658bdfde891af1c01c"
        },
        "date": 1776076891575,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 154033.2642896148,
            "unit": "iter/sec",
            "range": "stddev: 0.0000010082346542510767",
            "extra": "mean: 6.492104186792994 usec\nrounds: 14474"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 89745.2401369155,
            "unit": "iter/sec",
            "range": "stddev: 0.0000011532253001550184",
            "extra": "mean: 11.142652228401174 usec\nrounds: 22348"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1301.5723540377062,
            "unit": "iter/sec",
            "range": "stddev: 0.00002139779499864621",
            "extra": "mean: 768.3015061727643 usec\nrounds: 81"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 829.9559783827755,
            "unit": "iter/sec",
            "range": "stddev: 0.00007583128117446224",
            "extra": "mean: 1.204883181814735 msec\nrounds: 11"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.056146642583120666,
            "unit": "iter/sec",
            "range": "stddev: 0.02353870339515237",
            "extra": "mean: 17.810503958800012 sec\nrounds: 5"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "865ab006b0f963fdf0e4230be1c1e1bc6b1cfe65",
          "message": "sid start approach icao code indexing",
          "timestamp": "2026-12-28T12:04:26+11:00",
          "tree_id": "332762c9ea0f4e9a54ea80eebe99966778b4fec6",
          "url": "https://github.com/jack-laverty/arinc424/commit/865ab006b0f963fdf0e4230be1c1e1bc6b1cfe65"
        },
        "date": 1798420024178,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 166793.8571745165,
            "unit": "iter/sec",
            "range": "stddev: 0.0000011562134942779637",
            "extra": "mean: 5.995424633376633 usec\nrounds: 21004"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 97334.61418178622,
            "unit": "iter/sec",
            "range": "stddev: 0.0000016355464148490595",
            "extra": "mean: 10.27383740518412 usec\nrounds: 23863"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1264.6302218748756,
            "unit": "iter/sec",
            "range": "stddev: 0.00007448183917784434",
            "extra": "mean: 790.7449803923328 usec\nrounds: 51"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 892.3695266515916,
            "unit": "iter/sec",
            "range": "stddev: 0.0000877743123262789",
            "extra": "mean: 1.1206119999998954 msec\nrounds: 23"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.058343237484712034,
            "unit": "iter/sec",
            "range": "stddev: 0.11238392809494194",
            "extra": "mean: 17.139947029200002 sec\nrounds: 5"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "fa0864b30002c19602ade761ccc9facbab022d7c",
          "message": "fixes continuation record type guard",
          "timestamp": "2026-12-28T12:42:19+11:00",
          "tree_id": "ba61a6f926a518606c043c0ed6dca28d5930483e",
          "url": "https://github.com/jack-laverty/arinc424/commit/fa0864b30002c19602ade761ccc9facbab022d7c"
        },
        "date": 1798422238185,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 272738.67197024403,
            "unit": "iter/sec",
            "range": "stddev: 5.944118389839189e-7",
            "extra": "mean: 3.6665134165832582 usec\nrounds: 39876"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 159327.76729542212,
            "unit": "iter/sec",
            "range": "stddev: 8.210259908283708e-7",
            "extra": "mean: 6.276369881878916 usec\nrounds: 20320"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1808.77650011596,
            "unit": "iter/sec",
            "range": "stddev: 0.00032878929990363205",
            "extra": "mean: 552.859902777314 usec\nrounds: 72"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 1389.5173077399236,
            "unit": "iter/sec",
            "range": "stddev: 0.000047916959974169086",
            "extra": "mean: 719.6743750004231 usec\nrounds: 8"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.10220417935749608,
            "unit": "iter/sec",
            "range": "stddev: 0.10339788382737576",
            "extra": "mean: 9.784335692399997 sec\nrounds: 5"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "4fa8891c88fffd0f063c7e1d5c8fc428aa4c8ad4",
          "message": "adds diff tools to api",
          "timestamp": "2026-12-28T13:32:33+11:00",
          "tree_id": "b64e05f570e5fa33b0b1df31af364e3df64f31d6",
          "url": "https://github.com/jack-laverty/arinc424/commit/4fa8891c88fffd0f063c7e1d5c8fc428aa4c8ad4"
        },
        "date": 1798425309824,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 175600.23114272635,
            "unit": "iter/sec",
            "range": "stddev: 7.085115067620923e-7",
            "extra": "mean: 5.694753324027283 usec\nrounds: 29557"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 100376.42060529134,
            "unit": "iter/sec",
            "range": "stddev: 0.0000010811462915715404",
            "extra": "mean: 9.96249910058344 usec\nrounds: 23344"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1244.6206745347768,
            "unit": "iter/sec",
            "range": "stddev: 0.00046879232563991325",
            "extra": "mean: 803.4576481495353 usec\nrounds: 54"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 896.0527978152636,
            "unit": "iter/sec",
            "range": "stddev: 0.00011241798382461854",
            "extra": "mean: 1.1160056666729663 msec\nrounds: 15"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.05960571415641984,
            "unit": "iter/sec",
            "range": "stddev: 0.044494465086433975",
            "extra": "mean: 16.776915001399992 sec\nrounds: 5"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "committer": {
            "email": "jacktlaverty@gmail.com",
            "name": "Jack Laverty",
            "username": "jack-laverty"
          },
          "distinct": true,
          "id": "981146f8833c1b8bc97685e379de3fdad94c2949",
          "message": "bumping package version",
          "timestamp": "2026-12-28T13:52:30+11:00",
          "tree_id": "d66f558c7ea97d83a278b295fa252869adb8bbd9",
          "url": "https://github.com/jack-laverty/arinc424/commit/981146f8833c1b8bc97685e379de3fdad94c2949"
        },
        "date": 1798426486655,
        "tool": "pytest",
        "benches": [
          {
            "name": "tests/test_benchmark.py::test_read_benchmark",
            "value": 194165.55902137552,
            "unit": "iter/sec",
            "range": "stddev: 6.534629016492403e-7",
            "extra": "mean: 5.150243972412794 usec\nrounds: 21609"
          },
          {
            "name": "tests/test_benchmark.py::test_json_benchmark",
            "value": 116147.09547652367,
            "unit": "iter/sec",
            "range": "stddev: 9.699176627687293e-7",
            "extra": "mean: 8.609771909467387 usec\nrounds: 27568"
          },
          {
            "name": "tests/test_benchmark.py::test_decode_benchmark",
            "value": 1317.612893888505,
            "unit": "iter/sec",
            "range": "stddev: 0.0004308143386689702",
            "extra": "mean: 758.9482500044653 usec\nrounds: 40"
          },
          {
            "name": "tests/test_benchmark.py::test_read_file_benchmark",
            "value": 1027.2317862511077,
            "unit": "iter/sec",
            "range": "stddev: 0.00006508641366259205",
            "extra": "mean: 973.4901249984773 usec\nrounds: 8"
          },
          {
            "name": "tests/test_benchmark.py::test_faacifp_benchmark",
            "value": 0.0728588862073149,
            "unit": "iter/sec",
            "range": "stddev: 0.25056892064859376",
            "extra": "mean: 13.725161775799995 sec\nrounds: 5"
          }
        ]
      }
    ]
  }
}