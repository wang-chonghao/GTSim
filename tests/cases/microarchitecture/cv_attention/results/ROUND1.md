# PPU15 CV attention DSL tuning

256 query tokens; 64 heads; head dimension 512; rolling window 128. FP16 Q/KV/probability; FP32 scores, softmax and output. K and V alias. Best 65.829 μs vs 70.486 μs; 6.61% shorter. PPU15 profile unchanged, cold caches, full grid and final HBM writeback included.

| Candidate | μs | Cube busy | TSM KiB/CTA | Registers KiB/CTA |
|---|---:|---:|---:|---:|
| pv128 | 65.829 | 15.71% | 208.0 | 210.0 |
| pv256 | 66.795 | 15.48% | 208.0 | 210.0 |
| pv64 | 67.156 | 15.40% | 208.0 | 210.0 |
| baseline | 70.486 | 14.67% | 208.0 | 210.0 |
| q2h32_prefetch | 72.140 | 14.33% | 209.0 | 210.0 |
| pv32 | 72.865 | 14.19% | 208.0 | 210.0 |
| head32_pv256 | 77.613 | 13.32% | 208.0 | 210.0 |
| q2h32_serial | 80.621 | 12.83% | 209.0 | 210.0 |
| head32_overlap | 81.494 | 12.69% | 208.0 | 210.0 |
| head32_serial | 81.524 | 12.68% | 208.0 | 210.0 |
| q4h16_prefetch | 81.757 | 12.65% | 211.0 | 210.0 |
| cta32 | 87.257 | 11.85% | 168.0 | 113.0 |
| head16_overlap | 103.536 | 9.99% | 208.0 | 210.0 |
| head16_serial | 105.612 | 9.79% | 208.0 | 210.0 |
| cta32_head16 | 109.250 | 9.47% | 168.0 | 113.0 |
| q4h16_serial | 110.726 | 9.34% | 211.0 | 210.0 |
| cta16 | 122.717 | 8.43% | 148.0 | 64.5 |

17 candidates; winner replay identical. Full address coverage and 3-token numerical reconstruction pass. Not compiled or run on a PPU. See ../README.md for the model and input contract.
