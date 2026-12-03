set -e
S=/mnt/c/Users/mxpbx/AppData/Local/Temp/claude/48a53296d0850928/8203b786-59ae-4a36-b8be-7e90ce207e05/scratchpad/te
M=~/horizon-dev/jars-1182/mekanism/unpacked/Mekanism-1.18.2-10.2.5.465
cd ~/horizon-dev/kappa-tech/art/user
# Keep the user's drawings as they gave them; recolour from those each time.
mkdir -p original
for f in kappa_boiler_front kappa_casing_side kappa_casing_top kappa_casing_bottom moisture_turbine_front; do
  [ -f original/$f.png ] || cp $f.png original/$f.png
done
args=""
for f in kappa_boiler_front kappa_casing_side kappa_casing_top kappa_casing_bottom moisture_turbine_front; do
  args="$args $(pwd)/original/$f.png $(pwd)/$f.png"
done
python3 -I $S/remap.py $args
# The charger takes the recoloured casing, then its own greens follow the cell's.
cd ..
python3 -I $S/recolour.py $M/assets/mekanism/textures/block "$(pwd)/user/kappa_casing_side.png" "$(pwd)/user"
cd user
python3 -I $S/remap.py "$(pwd)/doll_charger_pad.png" "$(pwd)/doll_charger_pad.png" "$(pwd)/doll_charger_elements.png" "$(pwd)/doll_charger_elements.png"
# Preview: top row as the user drew them, bottom row now, the cell first in both.
P=$S/recolour_preview.png
ffmpeg -v error -y \
  -i kappa_cell.png -i original/kappa_boiler_front.png -i original/moisture_turbine_front.png -i original/kappa_casing_side.png -i original/kappa_casing_top.png -i original/kappa_casing_bottom.png -i $S/doll_charger_pad.png \
  -i kappa_cell.png -i kappa_boiler_front.png -i moisture_turbine_front.png -i kappa_casing_side.png -i kappa_casing_top.png -i kappa_casing_bottom.png -i doll_charger_pad.png \
  -filter_complex "[0][1][2][3][4][5][6]hstack=7[a];[7][8][9][10][11][12][13]hstack=7[b];[a][b]vstack=2,scale=896:256:flags=neighbor" $P
python3 -I $S/palette.py "$(pwd)/kappa_cell.png" "$(pwd)/kappa_boiler_front.png" | head -14
