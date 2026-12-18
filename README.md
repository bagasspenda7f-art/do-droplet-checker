# DigitalOcean Droplet Limit Checker

Cek batas droplet akun DigitalOcean (**3** atau **10**) hanya dengan API token, tanpa login.

Skrip memanggil `GET /v2/account` dan membaca field `droplet_limit`, lalu menghitung droplet yang sedang aktif lewat `GET /v2/droplets`.

## Fitur

- Tanpa dependensi, hanya Python 3.7+ (library bawaan)
- Cek banyak token sekaligus (multi-thread)
- Output tabel di terminal, opsional ekspor ke CSV
- Token dimasking di output

## Pemakaian

```bash
git clone https://github.com/bagasspenda7f-art/do-droplet-checker.git
cd do-droplet-checker

# satu atau beberapa token
python do_check.py dop_v1_xxxxxxxx

# dari environment variable
DO_TOKEN=dop_v1_xxxxxxxx python do_check.py

# dari file (satu token per baris)
cp tokens.example.txt tokens.txt
python do_check.py -f tokens.txt

# simpan ke CSV
python do_check.py -f tokens.txt -o hasil.csv
```

Opsi: `-f/--file`, `-o/--out`, `-t/--threads` (default 5).

## Contoh output

```
TOKEN           KATEGORI        LIMIT  AKTIF  STATUS    EMAIL / ERROR
--------------------------------------------------------------------------------
dop_v1...a1b2   10 DROPLETS     10     2      active    user@mail.com
dop_v1...c3d4   3 DROPLETS      3      0      active    foo@mail.com
dop_v1...e5f6   -               -             token tidak valid / dicabut
```

## Membuat API token

DigitalOcean Control Panel → API → Generate New Token. Scope **read** sudah cukup.

## Keamanan

- Jangan commit token. `tokens.txt`, `.env`, dan `*.csv` sudah ada di `.gitignore`.
- Gunakan hanya untuk akun dan token milik Anda sendiri atau yang Anda berwenang mengaksesnya.
- Error `429` berarti rate limit, kurangi dengan `-t 2`.

## Lisensi

MIT
