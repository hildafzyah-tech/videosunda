# Cara pakai di GitHub Codespaces
1. Upload folder ini ke repo (atau drag semua file ke Codespace).
2. Terminal:
   sudo apt-get update && sudo apt-get install -y ffmpeg
   pip install edge-tts
   python build.py                      # suara perempuan (Tuti)
   python build.py su-ID-JajangNeural   # suara laki-laki (Jajang)
3. Hasil: jh-asisten-tutorial-final.mp4

Tips:
- Teks dan waktu ada di narasi.json (start/end dalam detik). Edit saja lalu jalankan ulang.
- Kalau muncul peringatan "melebihi slot", persingkat teks segmen itu.
- Coba dua suara, pilih yang paling enak.
- Lafal istilah Arab bisa disesuaikan dengan menulis ejaannya (mis. "Mutholaah" -> "Muthola'ah").
