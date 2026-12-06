# Do early metrics predict later behavior? What does a run of misses mean?

> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](../docs/GAPS.md) before citing or acting on any result.

Days are counted from each person's first intention or ask. Spearman rho across people, 95% by resampling people. "Beyond" = partial rho after taking out the early enactment rate: does the metric add anything to the simplest one. Code: `scripts/validity.py`.

## 1. Early metric (days 0-13) vs later outcome (days 14-27)

| Early metric | Later outcome | Dataset | People | rho (95%) | Beyond early enactment rate (95%) |
|---|---|---|---|---|---|
| report rate, days 0-13 | report rate, days 14-27 | drink_less_mrt | 342 | 0.627 (0.557 to 0.691) | - |
| report rate, days 0-13 | report rate, days 14-27 | habitwalk | 40 | 0.743 (0.517 to 0.876) | - |
| report rate, days 0-13 | report rate, days 14-27 | heartsteps | 37 | 0.668 (0.329 to 0.861) | - |
| report rate, days 0-13 | report rate, days 14-27 | leichter_leben | 28 | 0.649 (0.33 to 0.83) | - |
| report rate, days 0-13 | report rate, days 14-27 | lifesnaps | 71 | 0.805 (0.69 to 0.889) | - |
| report rate, days 0-13 | report rate, days 14-27 | openesm | 734 | 0.821 (0.79 to 0.849) | - |
| report rate, days 0-13 | report rate, days 14-27 | planning_studying | 332 | 0.588 (0.502 to 0.657) | - |
| report rate, days 0-13 | report rate, days 14-27 | pmdata | 16 | 0.529 (0.103 to 0.811) | - |
| report rate, days 0-13 | report rate, days 14-27 | procrastination_diaries | 565 | 0.621 (0.561 to 0.679) | - |
| report rate, days 0-13 | report rate, days 14-27 | procrastination_phone | 203 | 0.733 (0.648 to 0.805) | - |
| report rate, days 0-13 | report rate, days 14-27 | smartpa | 52 | 0.887 (0.784 to 0.939) | - |
| report rate, days 0-13 | report rate, days 14-27 | staywell_mrt | 810 | 0.725 (0.68 to 0.759) | - |
| report rate, days 0-13 | report rate, days 14-27 | stress_r01 | 79 | 0.6 (0.399 to 0.744) | - |
| report rate, days 0-13 | report rate, days 14-27 | uic | 25 | 0.631 (0.31 to 0.866) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | habitwalk | 33 | 0.187 (-0.212 to 0.515) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | leichter_leben | 26 | -0.009 (-0.394 to 0.385) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | lifesnaps | 31 | 0.19 (-0.186 to 0.538) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | planning_studying | 300 | 0.365 (0.26 to 0.479) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | procrastination_diaries | 327 | 0.321 (0.228 to 0.428) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | smartpa | 27 | 0.464 (0.088 to 0.74) | - |
| report rate, days 0-13 | enactment rate, days 14-27 | stress_r01 | 71 | -0.019 (-0.228 to 0.201) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | goodreads_toread | 454 | 0.469 (0.368 to 0.564) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | habitwalk | 33 | 0.605 (0.317 to 0.804) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | leichter_leben | 26 | 0.521 (0.132 to 0.749) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | lifesnaps | 23 | 0.597 (0.182 to 0.85) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | planning_studying | 299 | 0.558 (0.445 to 0.639) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | procrastination_diaries | 327 | 0.751 (0.699 to 0.799) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | smartpa | 27 | 0.545 (0.227 to 0.788) | - |
| enactment rate, days 0-13 | enactment rate, days 14-27 | stress_r01 | 67 | 0.535 (0.323 to 0.703) | - |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | goodreads_toread | 390 | 0.296 (0.146 to 0.44) | 0.079 (-0.076 to 0.235) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | habitwalk | 23 | 0.755 (0.546 to 0.907) | 0.523 (0.14 to 0.801) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | leichter_leben | 26 | 0.553 (0.171 to 0.819) | 0.3 (-0.193 to 0.682) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | lifesnaps | 15 | 0.065 (-0.482 to 0.705) | -0.079 (-0.563 to 0.556) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | planning_studying | 114 | 0.369 (0.195 to 0.541) | 0.115 (-0.077 to 0.311) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | procrastination_diaries | 238 | 0.521 (0.405 to 0.607) | 0.025 (-0.082 to 0.157) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | smartpa | 26 | 0.305 (-0.161 to 0.662) | 0.105 (-0.267 to 0.458) |
| return within 2 days after a miss, days 0-13 | enactment rate, days 14-27 | stress_r01 | 61 | 0.376 (0.162 to 0.579) | 0.137 (-0.21 to 0.413) |
| rated intention strength, days 0-13 | enactment rate, days 14-27 | leichter_leben | 26 | -0.479 (-0.75 to -0.116) | -0.3 (-0.725 to 0.142) |
| rated intention strength, days 0-13 | enactment rate, days 14-27 | planning_studying | 298 | 0.152 (0.033 to 0.266) | 0.047 (-0.053 to 0.181) |
| rated intention strength, days 0-13 | enactment rate, days 14-27 | stress_r01 | 67 | 0.153 (-0.098 to 0.384) | -0.008 (-0.247 to 0.26) |
| report rate, days 0-13 | any report or intention in days 14-27 | drink_less_mrt | 348 | 0.603 (0.522 to 0.677) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | habitwalk | 40 | 0.495 (0.271 to 0.67) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | lifesnaps | 71 | 0.691 (0.564 to 0.791) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | openesm | 740 | 0.159 (0.088 to 0.216) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | planning_studying | 339 | 0.172 (0.091 to 0.252) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | procrastination_diaries | 568 | 0.261 (0.162 to 0.343) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | procrastination_phone | 209 | 0.048 (-0.086 to 0.2) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | smartpa | 52 | 0.588 (0.334 to 0.709) | - |
| report rate, days 0-13 | any report or intention in days 14-27 | staywell_mrt | 813 | 0.652 (0.614 to 0.689) | - |
| enactment rate, days 0-13 | any report or intention in days 14-27 | habitwalk | 36 | 0.269 (0.237 to 0.481) | - |
| enactment rate, days 0-13 | any report or intention in days 14-27 | planning_studying | 328 | 0.09 (0.042 to 0.148) | - |
| enactment rate, days 0-13 | any report or intention in days 14-27 | procrastination_diaries | 334 | -0.001 (-0.019 to 0.017) | - |
| enactment rate, days 0-13 | any report or intention in days 14-27 | smartpa | 41 | 0.214 (0.174 to 0.428) | - |
| return within 2 days after a miss, days 0-13 | any report or intention in days 14-27 | habitwalk | 26 | 0.198 (0.071 to 0.485) | -0.028 (-0.457 to 0.257) |
| return within 2 days after a miss, days 0-13 | any report or intention in days 14-27 | planning_studying | 137 | 0.078 (-0.017 to 0.186) | 0.072 (-0.101 to 0.271) |
| return within 2 days after a miss, days 0-13 | any report or intention in days 14-27 | procrastination_diaries | 245 | -0.105 (-0.174 to -0.071) | -0.093 (-0.154 to -0.053) |
| return within 2 days after a miss, days 0-13 | any report or intention in days 14-27 | smartpa | 38 | -0.06 (-0.196 to 0.015) | -0.18 (-0.451 to -0.069) |

## 2. After k misses in a row

Next done: chance the next intention is enacted (or the next ask answered). Never again: chance there is no later success at all. 3 = 3 or more.

| Dataset | Of | Misses in a row | People | Decisions | Next done (95%) | Never again (95%) |
|---|---|---|---|---|---|---|
| college_goals | asks | 0 | 2721 | 4807 | 0.922 (0.914 to 0.929) | 0.036 (0.031 to 0.041) |
| college_goals | asks | 1 | 739 | 739 | 0.815 (0.785 to 0.843) | 0.087 (0.068 to 0.108) |
| college_goals | asks | 2 | 104 | 104 | 0.702 (0.615 to 0.798) | 0.298 (0.212 to 0.385) |
| drink_less_mrt | asks | 0 | 206 | 768 | 0.354 (0.309 to 0.401) | 0.241 (0.212 to 0.276) |
| drink_less_mrt | asks | 1 | 349 | 737 | 0.212 (0.181 to 0.246) | 0.419 (0.381 to 0.461) |
| drink_less_mrt | asks | 2 | 344 | 563 | 0.167 (0.131 to 0.2) | 0.517 (0.478 to 0.557) |
| drink_less_mrt | asks | 3 | 336 | 3841 | 0.046 (0.039 to 0.056) | 0.837 (0.804 to 0.865) |
| habitwalk | asks | 0 | 40 | 2785 | 0.684 (0.594 to 0.745) | 0.008 (0.005 to 0.012) |
| habitwalk | asks | 1 | 40 | 889 | 0.69 (0.585 to 0.772) | 0.024 (0.015 to 0.036) |
| habitwalk | asks | 2 | 37 | 274 | 0.361 (0.298 to 0.441) | 0.069 (0.046 to 0.107) |
| habitwalk | asks | 3 | 33 | 2210 | 0.071 (0.042 to 0.104) | 0.682 (0.514 to 0.808) |
| heartsteps | asks | 0 | 37 | 2007 | 0.607 (0.548 to 0.655) | 0.008 (0.005 to 0.012) |
| heartsteps | asks | 1 | 37 | 791 | 0.503 (0.443 to 0.557) | 0.011 (0.005 to 0.018) |
| heartsteps | asks | 2 | 37 | 392 | 0.434 (0.377 to 0.488) | 0.02 (0.008 to 0.033) |
| heartsteps | asks | 3 | 33 | 688 | 0.311 (0.256 to 0.382) | 0.038 (0.002 to 0.089) |
| leichter_leben | asks | 0 | 28 | 1077 | 0.862 (0.815 to 0.901) | 0.018 (0.012 to 0.024) |
| leichter_leben | asks | 1 | 26 | 146 | 0.596 (0.507 to 0.681) | 0.062 (0.032 to 0.097) |
| leichter_leben | asks | 2 | 19 | 58 | 0.345 (0.235 to 0.444) | 0.138 (0.082 to 0.196) |
| leichter_leben | asks | 3 | 17 | 263 | 0.114 (0.07 to 0.195) | 0.696 (0.514 to 0.806) |
| lifesnaps | asks | 0 | 63 | 2327 | 0.893 (0.856 to 0.919) | 0.021 (0.016 to 0.026) |
| lifesnaps | asks | 1 | 67 | 285 | 0.418 (0.348 to 0.5) | 0.147 (0.116 to 0.191) |
| lifesnaps | asks | 2 | 58 | 164 | 0.244 (0.173 to 0.32) | 0.244 (0.192 to 0.311) |
| lifesnaps | asks | 3 | 53 | 2117 | 0.04 (0.028 to 0.055) | 0.64 (0.508 to 0.755) |
| openesm | asks | 0 | 4965 | 249429 | 0.859 (0.856 to 0.863) | 0.006 (0.006 to 0.006) |
| openesm | asks | 1 | 4592 | 35582 | 0.633 (0.626 to 0.641) | 0.022 (0.021 to 0.023) |
| openesm | asks | 2 | 3350 | 12843 | 0.514 (0.503 to 0.524) | 0.046 (0.042 to 0.049) |
| openesm | asks | 3 | 2191 | 33439 | 0.169 (0.16 to 0.181) | 0.338 (0.313 to 0.362) |
| planning_studying | asks | 0 | 356 | 9349 | 0.825 (0.807 to 0.837) | 0.016 (0.014 to 0.018) |
| planning_studying | asks | 1 | 330 | 1578 | 0.646 (0.619 to 0.674) | 0.016 (0.01 to 0.021) |
| planning_studying | asks | 2 | 230 | 545 | 0.534 (0.491 to 0.579) | 0.022 (0.011 to 0.034) |
| planning_studying | asks | 3 | 139 | 763 | 0.317 (0.277 to 0.371) | 0.066 (0.009 to 0.126) |
| pmdata | asks | 0 | 16 | 1723 | 0.822 (0.752 to 0.879) | 0.009 (0.007 to 0.01) |
| pmdata | asks | 1 | 16 | 298 | 0.654 (0.582 to 0.741) | 0.023 (0.011 to 0.04) |
| procrastination_diaries | asks | 0 | 789 | 56736 | 0.932 (0.925 to 0.937) | 0.004 (0.003 to 0.004) |
| procrastination_diaries | asks | 1 | 581 | 3884 | 0.811 (0.783 to 0.835) | 0.031 (0.026 to 0.038) |
| procrastination_diaries | asks | 2 | 242 | 733 | 0.452 (0.398 to 0.501) | 0.162 (0.135 to 0.201) |
| procrastination_diaries | asks | 3 | 183 | 4236 | 0.067 (0.049 to 0.085) | 0.611 (0.493 to 0.723) |
| procrastination_phone | asks | 0 | 251 | 27858 | 0.862 (0.852 to 0.871) | 0.001 (0.001 to 0.002) |
| procrastination_phone | asks | 1 | 222 | 3884 | 0.777 (0.752 to 0.8) | 0.004 (0.002 to 0.006) |
| procrastination_phone | asks | 2 | 176 | 858 | 0.617 (0.559 to 0.665) | 0.012 (0.005 to 0.018) |
| procrastination_phone | asks | 3 | 99 | 934 | 0.342 (0.291 to 0.402) | 0.101 (0.031 to 0.192) |
| sam_smoking | asks | 0 | 668 | 1842 | 0.92 (0.908 to 0.932) | 0.08 (0.068 to 0.092) |
| smartpa | asks | 0 | 52 | 2928 | 0.811 (0.772 to 0.848) | 0.009 (0.006 to 0.012) |
| smartpa | asks | 1 | 51 | 558 | 0.668 (0.608 to 0.725) | 0.034 (0.022 to 0.047) |
| smartpa | asks | 2 | 42 | 183 | 0.568 (0.476 to 0.668) | 0.093 (0.057 to 0.136) |
| smartpa | asks | 3 | 30 | 647 | 0.096 (0.046 to 0.193) | 0.76 (0.575 to 0.876) |
| smoking_lapse_ema | asks | 0 | 38 | 4657 | 0.816 (0.79 to 0.841) | 0.004 (0.003 to 0.005) |
| smoking_lapse_ema | asks | 1 | 38 | 859 | 0.679 (0.64 to 0.711) | 0.014 (0.008 to 0.02) |
| smoking_lapse_ema | asks | 2 | 37 | 267 | 0.562 (0.482 to 0.629) | 0.011 (0.0 to 0.024) |
| smoking_lapse_ema | asks | 3 | 33 | 259 | 0.44 (0.365 to 0.542) | 0.093 (0.0 to 0.25) |
| staywell_mrt | asks | 0 | 782 | 28158 | 0.845 (0.837 to 0.854) | 0.024 (0.023 to 0.025) |
| staywell_mrt | asks | 1 | 933 | 4300 | 0.481 (0.464 to 0.498) | 0.119 (0.11 to 0.13) |
| staywell_mrt | asks | 2 | 829 | 2136 | 0.371 (0.351 to 0.392) | 0.194 (0.178 to 0.209) |
| staywell_mrt | asks | 3 | 649 | 13074 | 0.071 (0.062 to 0.081) | 0.703 (0.664 to 0.741) |
| steph_coach | asks | 0 | 117 | 304 | 0.868 (0.828 to 0.906) | 0.132 (0.095 to 0.168) |
| stress_r01 | asks | 0 | 79 | 84169 | 0.762 (0.739 to 0.785) | 0.0 (0.0 to 0.001) |
| stress_r01 | asks | 1 | 79 | 20061 | 0.639 (0.608 to 0.669) | 0.001 (0.001 to 0.002) |
| stress_r01 | asks | 2 | 79 | 7226 | 0.529 (0.492 to 0.578) | 0.002 (0.002 to 0.004) |
| stress_r01 | asks | 3 | 79 | 16275 | 0.208 (0.169 to 0.255) | 0.031 (0.005 to 0.059) |
| uic | asks | 0 | 26 | 1254 | 0.603 (0.542 to 0.666) | 0.014 (0.009 to 0.02) |
| uic | asks | 1 | 26 | 509 | 0.572 (0.513 to 0.636) | 0.028 (0.018 to 0.037) |
| uic | asks | 2 | 26 | 209 | 0.622 (0.549 to 0.695) | 0.024 (0.005 to 0.047) |
| uic | asks | 3 | 20 | 133 | 0.556 (0.493 to 0.641) | 0.045 (0.0 to 0.115) |
| wealth_ema | asks | 0 | 624 | 31769 | 0.726 (0.715 to 0.737) | 0.006 (0.005 to 0.007) |
| wealth_ema | asks | 1 | 626 | 8813 | 0.555 (0.541 to 0.569) | 0.011 (0.009 to 0.013) |
| wealth_ema | asks | 2 | 606 | 3883 | 0.483 (0.467 to 0.502) | 0.015 (0.011 to 0.018) |
| wealth_ema | asks | 3 | 522 | 5461 | 0.357 (0.334 to 0.385) | 0.072 (0.036 to 0.117) |
| college_goals | intentions | 0 | 716 | 951 | 0.587 (0.553 to 0.614) | 0.292 (0.264 to 0.319) |
| college_goals | intentions | 1 | 908 | 908 | 0.363 (0.33 to 0.4) | 0.523 (0.488 to 0.556) |
| college_goals | intentions | 2 | 350 | 350 | 0.294 (0.246 to 0.34) | 0.706 (0.657 to 0.749) |
| goodreads_toread | intentions | 0 | 9545 | 24481 | 0.329 (0.318 to 0.341) | 0.324 (0.312 to 0.339) |
| goodreads_toread | intentions | 1 | 54070 | 65678 | 0.069 (0.066 to 0.072) | 0.766 (0.758 to 0.773) |
| goodreads_toread | intentions | 2 | 37675 | 45357 | 0.056 (0.053 to 0.059) | 0.761 (0.75 to 0.769) |
| goodreads_toread | intentions | 3 | 28496 | 309486 | 0.027 (0.026 to 0.028) | 0.744 (0.726 to 0.76) |
| habitwalk | intentions | 0 | 39 | 1558 | 0.721 (0.658 to 0.764) | 0.015 (0.01 to 0.023) |
| habitwalk | intentions | 1 | 37 | 436 | 0.585 (0.508 to 0.681) | 0.041 (0.027 to 0.061) |
| habitwalk | intentions | 2 | 34 | 177 | 0.48 (0.39 to 0.574) | 0.079 (0.045 to 0.12) |
| habitwalk | intentions | 3 | 26 | 405 | 0.193 (0.141 to 0.262) | 0.314 (0.125 to 0.512) |
| leichter_leben | intentions | 0 | 28 | 676 | 0.425 (0.357 to 0.482) | 0.028 (0.018 to 0.041) |
| leichter_leben | intentions | 1 | 28 | 397 | 0.39 (0.305 to 0.481) | 0.033 (0.019 to 0.053) |
| leichter_leben | intentions | 2 | 28 | 240 | 0.283 (0.202 to 0.353) | 0.046 (0.025 to 0.071) |
| leichter_leben | intentions | 3 | 28 | 508 | 0.317 (0.257 to 0.406) | 0.03 (0.005 to 0.067) |
| lifesnaps | intentions | 0 | 49 | 1073 | 0.807 (0.761 to 0.846) | 0.016 (0.01 to 0.024) |
| lifesnaps | intentions | 1 | 40 | 214 | 0.659 (0.566 to 0.743) | 0.061 (0.035 to 0.09) |
| lifesnaps | intentions | 2 | 25 | 65 | 0.662 (0.535 to 0.804) | 0.077 (0.027 to 0.151) |
| oulad | intentions | 0 | 23333 | 108237 | 0.687 (0.682 to 0.691) | 0.128 (0.126 to 0.13) |
| oulad | intentions | 1 | 25706 | 42549 | 0.467 (0.46 to 0.473) | 0.417 (0.411 to 0.423) |
| oulad | intentions | 2 | 19527 | 21467 | 0.074 (0.07 to 0.077) | 0.769 (0.763 to 0.774) |
| oulad | intentions | 3 | 17369 | 82052 | 0.041 (0.04 to 0.042) | 0.93 (0.926 to 0.932) |
| persuasion_for_good | intentions | 1 | 25 | 25 | 0.52 (0.32 to 0.72) | 0.48 (0.28 to 0.68) |
| planning_studying | intentions | 0 | 348 | 7498 | 0.893 (0.879 to 0.901) | 0.02 (0.017 to 0.023) |
| planning_studying | intentions | 1 | 289 | 796 | 0.656 (0.617 to 0.691) | 0.116 (0.096 to 0.138) |
| planning_studying | intentions | 2 | 151 | 246 | 0.402 (0.346 to 0.471) | 0.26 (0.216 to 0.307) |
| planning_studying | intentions | 3 | 93 | 559 | 0.148 (0.115 to 0.194) | 0.542 (0.411 to 0.65) |
| procrastination_diaries | intentions | 0 | 484 | 7171 | 0.75 (0.73 to 0.768) | 0.024 (0.02 to 0.028) |
| procrastination_diaries | intentions | 1 | 494 | 1963 | 0.501 (0.473 to 0.528) | 0.066 (0.056 to 0.076) |
| procrastination_diaries | intentions | 2 | 395 | 935 | 0.398 (0.368 to 0.431) | 0.09 (0.073 to 0.106) |
| procrastination_diaries | intentions | 3 | 319 | 1934 | 0.248 (0.222 to 0.283) | 0.228 (0.153 to 0.302) |
| sam_smoking | intentions | 0 | 601 | 1557 | 0.922 (0.906 to 0.935) | 0.04 (0.031 to 0.052) |
| sam_smoking | intentions | 1 | 109 | 113 | 0.619 (0.541 to 0.703) | 0.274 (0.198 to 0.355) |
| sam_smoking | intentions | 2 | 22 | 22 | 0.5 (0.273 to 0.727) | 0.455 (0.227 to 0.682) |
| smartpa | intentions | 0 | 43 | 492 | 0.659 (0.589 to 0.713) | 0.037 (0.024 to 0.056) |
| smartpa | intentions | 1 | 44 | 169 | 0.568 (0.482 to 0.648) | 0.036 (0.011 to 0.066) |
| smartpa | intentions | 2 | 35 | 70 | 0.543 (0.417 to 0.662) | 0.043 (0.0 to 0.095) |
| smartpa | intentions | 3 | 21 | 67 | 0.433 (0.314 to 0.612) | 0.06 (0.0 to 0.13) |
| smoking_lapse_ema | intentions | 0 | 33 | 241 | 0.913 (0.858 to 0.957) | 0.033 (0.015 to 0.062) |
| smoking_lapse_ema | intentions | 1 | 25 | 35 | 0.486 (0.324 to 0.667) | 0.229 (0.1 to 0.343) |
| steph_coach | intentions | 0 | 91 | 223 | 0.731 (0.657 to 0.79) | 0.126 (0.084 to 0.175) |
| steph_coach | intentions | 1 | 68 | 83 | 0.614 (0.512 to 0.713) | 0.205 (0.122 to 0.278) |
| steph_coach | intentions | 2 | 23 | 23 | 0.478 (0.304 to 0.652) | 0.348 (0.174 to 0.522) |
| stress_r01 | intentions | 0 | 79 | 6320 | 0.625 (0.582 to 0.67) | 0.006 (0.005 to 0.009) |
| stress_r01 | intentions | 1 | 79 | 2388 | 0.502 (0.468 to 0.539) | 0.01 (0.007 to 0.014) |
| stress_r01 | intentions | 2 | 76 | 1183 | 0.46 (0.412 to 0.514) | 0.015 (0.009 to 0.022) |
| stress_r01 | intentions | 3 | 71 | 2214 | 0.28 (0.241 to 0.338) | 0.048 (0.019 to 0.075) |
