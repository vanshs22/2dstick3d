"""sfx_cc0: recorded sound effects (CC0) from OpenGameArt, fetched once per machine into assets/sfx (not in git), listed in LICENCES.md.
    python3 tools/sfx_cc0.py          downloads both packs and checks them against the hashes below"""
import hashlib, io, os, urllib.request, zipfile
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx')
PACKS = (('https://opengameart.org/sites/default/files/100-CC0-SFX_0.zip', 'a5c135878c132f1c59cca54e60061c296cd0ac27ad031ca2c41b8cd5cab3c706'),
         ('https://opengameart.org/sites/default/files/sfx_100_v2.zip', '0fc61b4494e2e893c0c015ced4877b3f689c7d84a48cb61daecd7ddb52db797b'))


def path(name): return os.path.join(DIR, name + '.ogg')


def fetch():
    os.makedirs(DIR, exist_ok=True)
    for url, want in PACKS:
        d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-client'}), timeout=120).read()
        assert hashlib.sha256(d).hexdigest() == want, f'{url} is not the file that was checked'
        Z = zipfile.ZipFile(io.BytesIO(d))
        for i in Z.infolist():
            n = os.path.basename(i.filename)
            if n.endswith('.ogg'): open(os.path.join(DIR, n), 'wb').write(Z.read(i))   # only the file name: nothing in the zip chooses where it goes
    print(len(os.listdir(DIR)), 'sounds in', os.path.normpath(DIR))


if __name__ == '__main__': fetch()
