#!/usr/bin/env bash
# Generate the 6 base panels for "The Walk" storyboard (Project-ASHBORN Game 1).
#
# z-ai image API constraints (learned from 400/429 errors):
#   - CLI accepts only: 1024x1024, 768x1344, 864x1152, 1344x768, 1152x864,
#     1440x720, 720x1440; API additionally requires 32-multiples
#     -> 1440x720 is rejected by the API (720 % 32 != 0)
#     -> widest size valid for BOTH: 1344x768 (16:9)
#   - parallel calls get 429-rate-limited -> generate sequentially
# Each panel retries up to 3 times on failure (transient 500s happen).
set -u

OUT=/home/z/my-project/download/Project-ASHBORN/game-1/assets/storyboard/the_walk/raw
LOG=/tmp/the_walk_gen.log
mkdir -p "$OUT"
SIZE=1344x768

STYLE="Photorealistic film still, Korean thriller drama cinematography, cool blue-grey dawn light, atmospheric steam and morning mist, muted desaturated colors, shallow depth of field, 35mm anamorphic lens, subtle film grain, high quality, detailed. No text overlays, no captions, no watermark."

declare -A P
P[p1_market_base]="Cinematic film still, over-the-shoulder third-person view from directly behind the subject: a 24-year-old Bangladeshi man, slim, short black hair, neat and tidy, wearing a worn dark green work jacket, grey work trousers and a small backpack, walking away from camera down the middle of a narrow immigrant market street at dawn in a Korean harbor town. Street food carts with thick steam rising, stacked wooden crates, laundry lines strung overhead between low buildings, shop signs in Bengali and Korean script blurred in the background, wet asphalt reflecting cool blue-grey dawn light, morning mist. $STYLE"
P[p2_flicker1_base]="Cinematic film still, exactly the same over-the-shoulder third-person view from directly behind the subject, same narrow Korean immigrant market street at dawn, same food carts with steam, stacked wooden crates, laundry lines overhead, wet asphalt, morning mist: but the walking man is replaced by a soldier in black military tactical gear, plate carrier, tactical gloves, combat boots striking the wet asphalt, and a dark smear of blood stained into the wet ground behind his boots. The soldier has the same slim build and walks at the same calm pace, composed. Cold flash-like exposure, slightly overexposed highlights. Photorealistic Korean thriller drama cinematography, desaturated cold color grade, shallow depth of field, 35mm anamorphic lens, subtle film grain, high quality, detailed. No text overlays, no captions, no watermark."
P[p3_ajumma_base]="Cinematic film still at dawn in a narrow Korean immigrant market street: on the left third of the frame an older Korean woman ajumma in a padded quilted vest and apron stands beside her jjajangmyeon noodle cart, ladling noodles, thick steam rising around her; in the soft-focus mid-ground a 24-year-old Bangladeshi man in a worn dark green work jacket is seen FROM BEHIND, back to camera, walking away from camera down the street; the right third of the frame is a misty quiet street with soft out-of-focus negative space and no people. Crates, laundry lines overhead, blurred Bengali and Korean shop signs, wet asphalt, cool blue-grey dawn light, morning mist. $STYLE"
P[p4_flicker2_base]="Cinematic film still, camera placed directly behind the subject so that only his back is visible, face not visible at all: a man in black military tactical gear, plate carrier and tactical gloves, seen from behind walking away from camera down a dark narrow industrial service corridor at night. He holds a rifle lowered by its stock in his right hand, muzzle pointing down at the floor, arm relaxed at his side. Bodies lie motionless on the floor at the edges of the corridor, in deep shadow, restrained and not graphic. Dim cold emergency lighting, ceiling pipes with faint vapor, wet concrete floor with dark stains. Cold flash-like exposure, deep shadows. Photorealistic Korean thriller drama cinematography, desaturated cold color grade, shallow depth of field, 35mm anamorphic lens, subtle film grain, high quality, detailed. No text overlays, no captions, no watermark."
P[p5_mateo_kim_base]="Cinematic film still at dawn in a Korean container yard: on the LEFT half of the frame two men stand talking near stacked shipping containers, a young Filipino man in a canvas work jacket and work cap, and an older Korean yard foreman in a hi-vis vest over a work jacket with his arms crossed; the RIGHT half of the frame is completely empty, only rows of misty stacked shipping containers in soft focus, no people on the right side; far away in the blurred background a tiny distant figure of a man in a dark green work jacket walks along the fence line. Morning mist, wet ground, tall harbor cranes rising softly out of focus, cool blue-grey dawn light. $STYLE"
P[p6_gate_base]="Cinematic film still at dawn: over-the-shoulder third-person view from behind a 24-year-old Bangladeshi man in a worn dark green work jacket and small backpack, arriving at the small security gate of a shipping container yard; a middle-aged Korean guard in a grey guard uniform and cap stands at the gate booth window giving him a small nod; the man's hand is near his jacket pocket holding a small key fob; beyond the gate rows of shipping containers and tall harbor cranes fade into thick morning mist, a small gate light glowing, wet asphalt, cool blue-grey dawn light. $STYLE"

gen() {
  local name=$1
  if [ -s "$OUT/$name.png" ]; then
    echo "=== $name: already exists, skip"
    return 0
  fi
  for attempt in 1 2 3; do
    echo "=== $name (attempt $attempt) ==="
    z-ai image -p "${P[$name]}" -o "$OUT/$name.png" -s "$SIZE" >>"$LOG" 2>&1
    if [ -s "$OUT/$name.png" ]; then
      return 0
    fi
    tail -2 "$LOG"
    sleep $((attempt * 15))
  done
  echo "FAILED: $name"
  return 1
}

fail=0
for name in p1_market_base p2_flicker1_base p3_ajumma_base p4_flicker2_base p5_mateo_kim_base p6_gate_base; do
  gen "$name" || fail=1
  sleep 3
done

echo "--- raw panel files ---"
ls -la "$OUT"
[ "$fail" -eq 0 ]
