# PPU15 CV attention DSL tuning

256 query tokens; 64 heads; head dimension 512; rolling window 128. FP16 Q/KV/probability; FP32 scores, softmax and output. K and V alias. Best 44.434 μs vs 70.486 μs; 36.96% shorter. PPU15 profile unchanged, cold caches, full grid and final HBM writeback included.

| Candidate | μs | Cube busy | TSM KiB/CTA | Registers KiB/CTA |
|---|---:|---:|---:|---:|
| k64_s4 | 44.434 | 23.27% | 199.0 | 404.0 |
| k64_s4_pv256 | 44.539 | 23.22% | 199.0 | 404.0 |
| k128_s4 | 44.931 | 23.02% | 231.0 | 404.0 |
| k128_s5 | 45.144 | 22.91% | 247.0 | 404.0 |
| k64_s10 | 45.869 | 22.54% | 247.0 | 404.0 |
| k128_s3 | 46.129 | 22.42% | 215.0 | 404.0 |
| k64_s3 | 46.205 | 22.38% | 191.0 | 404.0 |
| k256_s2 | 46.406 | 22.28% | 231.0 | 404.0 |
| k64_s8 | 46.657 | 22.16% | 231.0 | 404.0 |
| k128_s2 | 46.799 | 22.10% | 199.0 | 404.0 |
| k64_s2 | 50.609 | 20.43% | 183.0 | 404.0 |
| q8h64_slots2_pv128 | 51.106 | 20.23% | 231.0 | 404.0 |
| q8h64_slots2_pv256 | 51.842 | 19.95% | 231.0 | 404.0 |
| q8h64_slots2_pv64 | 52.569 | 19.67% | 231.0 | 404.0 |
| q4h64_slots2_pv256 | 54.957 | 18.82% | 227.0 | 404.0 |
| q8h64_slots2_pv512 | 55.006 | 18.80% | 231.0 | 404.0 |
| q4h64_slots2_pv128 | 55.163 | 18.75% | 227.0 | 404.0 |
| q2h64_prefetch256 | 58.192 | 17.77% | 225.0 | 404.0 |
| q2h64_prefetch128 | 58.284 | 17.74% | 225.0 | 404.0 |
| q2h64_prefetch64 | 58.607 | 17.64% | 225.0 | 404.0 |
| q2h64_prefetch512 | 63.194 | 16.36% | 225.0 | 404.0 |
| pv128 | 65.829 | 15.71% | 208.0 | 210.0 |
| pv256 | 66.795 | 15.48% | 208.0 | 210.0 |
| pv64 | 67.156 | 15.40% | 208.0 | 210.0 |
| q8h64_slots2_serial128 | 69.727 | 14.83% | 231.0 | 404.0 |
| baseline | 70.486 | 14.67% | 208.0 | 210.0 |
| q2h64_serial128 | 70.733 | 14.62% | 225.0 | 404.0 |
| q2h32_prefetch | 72.140 | 14.33% | 209.0 | 210.0 |
| pv32 | 72.865 | 14.19% | 208.0 | 210.0 |
| head32_pv256 | 77.613 | 13.32% | 208.0 | 210.0 |
| q2h32_serial | 80.621 | 12.83% | 209.0 | 210.0 |
| head32_overlap | 81.494 | 12.69% | 208.0 | 210.0 |
| head32_serial | 81.524 | 12.68% | 208.0 | 210.0 |
| q4h16_prefetch | 81.757 | 12.65% | 211.0 | 210.0 |
| q16h64_slots2_pv256 | 83.323 | 12.41% | 239.0 | 404.0 |
| cta32 | 87.257 | 11.85% | 168.0 | 113.0 |
| head16_overlap | 103.536 | 9.99% | 208.0 | 210.0 |
| head16_serial | 105.612 | 9.79% | 208.0 | 210.0 |
| cta32_head16 | 109.250 | 9.47% | 168.0 | 113.0 |
| q4h16_serial | 110.726 | 9.34% | 211.0 | 210.0 |
| cta16 | 122.717 | 8.43% | 148.0 | 64.5 |

41 candidates; winner replay identical. Full address coverage and 3-token numerical reconstruction pass. Winner additionally passes all 256 tokens / 8,388,608 output elements. Not compiled or run on a PPU. See ../README.md for the model and input contract.
