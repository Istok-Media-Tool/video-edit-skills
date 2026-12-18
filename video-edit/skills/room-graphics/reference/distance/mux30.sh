cd "<your project>/Distance"; G=_rad/g1; V=_rad/sfx_voices; S=_rad/sfx_steps
until grep -q ENTDONE $G/ent30.log && grep -qE "cuhi done|Traceback" $G/cuhi30.log; do sleep 10; done
ffmpeg -nostdin -y -loglevel error -i Distance_edit_v25.mp4 -i $G/fam19.mp4 -i $G/ent30.mp4 -i $G/exit28.mp4 -i $G/door19.mp4 \
 -i $G/cuhi_0.mp4 -i $G/cuhi_1.mp4 -i $G/cuhi_2.mp4 -i $G/cuhi_3.mp4 \
 -i $V/dialog_track_v26.wav -i $V/dialog_track.wav -i $S/steps_track2.wav -i $S/steps_track3.wav -i $S/steps_exit.wav -filter_complex "\
[1:v]setpts=PTS+2511/30/TB[f];[2:v]setpts=PTS+2580/30/TB[e];[3:v]setpts=PTS+3462/30/TB[x];[4:v]setpts=PTS+2441/30/TB[d];\
[5:v]setpts=PTS+2835/30/TB[c0];[6:v]setpts=PTS+2997/30/TB[c1];[7:v]setpts=PTS+3087/30/TB[c2];[8:v]setpts=PTS+3375/30/TB[c3];\
[0:v][f]overlay=enable='between(n,2580,3588)':eof_action=pass[v1];[v1][e]overlay=enable='between(n,2580,2840)':eof_action=pass[v2];\
[v2][x]overlay=enable='between(n,3462,3588)':eof_action=pass[v3];[v3][d]overlay=enable='between(n,2441,2632)':eof_action=pass[v4];\
[v4][c0]overlay=enable='between(n,2835,2924)':eof_action=pass[v5];[v5][c1]overlay=enable='between(n,2997,3086)':eof_action=pass[v6];\
[v6][c2]overlay=enable='between(n,3087,3101)':eof_action=pass[v7];[v7][c3]overlay=enable='between(n,3375,3464)':eof_action=pass,format=yuv420p[v];\
[9:a]aresample=48000,volume=-1,adelay=83000|83000[od];[10:a]aresample=48000,adelay=83000|83000[nd];\
[11:a]aresample=48000,volume=-1,adelay=83000|83000[os];[12:a]aresample=48000,adelay=83000|83000[ns];[13:a]aresample=48000,adelay=83000|83000[xs];\
[0:a][od][nd][os][ns][xs]amix=inputs=6:normalize=0:duration=first[a]" -map "[v]" -map "[a]" -c:v h264_videotoolbox -q:v 75 -c:a aac -b:a 192k Distance_edit_v30.mp4
ffmpeg -nostdin -y -loglevel error -ss 80 -to 120 -i Distance_edit_v30.mp4 -c:v h264_videotoolbox -q:v 65 -pix_fmt yuv420p -c:a aac -b:a 128k Distance_v30_isecak_porodica.mp4
python3 $SKILLS/basic/scripts/check_video.py Distance_v30_isecak_porodica.mp4 2>&1 | tail -2
ffmpeg -nostdin -ss 80 -t 40 -i Distance_edit_v30.mp4 -vn -af volumedetect -f null - 2>&1 | grep -E "max_vol|mean_vol"
mkdir -p $G/review/ent30; ffmpeg -nostdin -y -loglevel error -ss 86.4 -t 8 -i Distance_edit_v30.mp4 -vf "fps=2,crop=1100:560:820:300,scale=550:-1" $G/review/ent30/%02d.jpg
for t in 113.5 114.9; do ffmpeg -nostdin -y -loglevel error -ss $t -i Distance_edit_v30.mp4 -frames:v 1 -vf scale=640:-1 $G/review/ent30/h$t.jpg; done
echo MUXDONE
