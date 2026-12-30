"""join: the rendered picture, the sound mix and the captions into the finished video.
    python3 studio/join.py <film dir> <out.mp4>      reads <film>/film.mp4 (gpu.py), snd/mix.wav (sound_mix.py), board/words.ass (storyboard.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import final_check as fc

if __name__ == '__main__':
    W, out = sys.argv[1], sys.argv[2]
    fc.ff('-i', f'{W}/film.mp4', '-i', f'{W}/snd/mix.wav', '-vf', f'{fc.grade(W + "/film.mp4")},ass={W}/board/words.ass:fontsdir={fc.FONTS}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)
