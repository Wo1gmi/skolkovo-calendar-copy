"""Filename exclusions explicitly requested by the library owner."""
import re
import html
import subprocess
import zipfile

EXCLUDED_RELEASE_ASSETS = {
    ('2024', '3f85e023faeaa7cde53b9c4a4f1774e2e6f8b1fef4275c4298b5f35eec680bbb.docx'),
    ('2024', 'b25337e753fded29a0e1e3d8acb9b488ef669b2b5eb230e60f7daed76ceb1654.docx'),
    ('2024', '07085d926d94a856136e29dbf7111f31b1e7059f7a62edbc465d12f4f8f6437a.docx'),
    ('2026', 'b2705b5f46f85e98ae0997be80faef564a5173b4e0f01af70c166baa315f1b47.pdf'),
    ('2026', '6e9f5f312e4a03527ebd453e73fe4839a251cdf5d4c45b899135f67835029a31.xlsx'),
    ('2026', '123dabccf52d3d95c1b9d731cb00e6abe68942e55b23360e00c39b3d7e611f26.xlsx'),
    ('2026', '9377609cd7249a80d5029b6b03f57b2222a8d9cbceafa202cceec5018d78c06e.py'),
    ('2026', '6694bf087853f4901a9a411f11388a0d7cc3b8123476434818a27c11a5693134.py'),
    ('2026', 'c2896d29563b964c14175905e4c149d1e79d6834c1202d0f7906aa2f43f7bdca.py'),
    ('2026', '1ec88f5e44cc076e56d494c03bc31eba993da50559e1dbe21a665cd47cc3ddd4.py'),
    ('2024', '9201504a019f1cb8427876075912a91588de9712174743d20806c0dc6601d3f1.pdf'),
    ('2026', '0673f1add30c92d2c32901d2b91a31d7f589367160988df8f6cd02ca6325fda7.docx'),
}


# Syllabi and assessment documents removed at the owner's request, matched by
# content (SHA-256) so that they stay out under any file name.
EXCLUDED_DIGESTS = {
    '5a1b7aea7ec4835c8bb984d6695e930effa35ff7310b1c1519121fde9c68040b',
    '0e9cd705afc39393c84f7636c5b6193808aa53dacd21478c49628a76fba0e6a4',
    'b47c99dda9a5cc94596a4f552da26f7d6a66c9ede586ab41d6bd65f0430cc43f',
    '2c0267281f31e48a1cfa68481f2d4b623db2ce945c3cba70e47a06e3aa381e36',
    '21615b42aa6231db3587bce909d547b023a947e814d216ac49f217fca1a73571',
    'aaab4efa638dde6dc142a9f806455bece9123891f0dfb6dd95000877c1534b9d',
    '0e5b0fe35d3ead11d26f328c601a9877a4053d223fb91ddf8991213664c38289',
    '83ec3d646ac42faf293b3cec93c20f61d96ce7390172d2e03e7275d67c23bc3d',
    '4c1427e5f744c565c44aa153dc6d2475589724fbed56ac10d2ccfe1d1b5d8673',
    '16ae94c596dd95e77a7ba4338e74d547b393d80647d91c79c6cb2872812bded0',
    '068247ade4424964b40781ebf6986e86b0f85877c88d876928d71b056799c543',
    '7d8370e310c2d86c7f810d9e5625aea6cb558fe95816729042bde47378494d2b',
    '8d00f5ee792755b4b7e6e2df65cb2a7ea12ecb1142cca99c0052839eae736d99',
    'e8ee928a1918a4f419e7838be44e368f32eb05d836d90b131903798504fb37a1',
    'faa2fd356069c485c9ff8525683727c712959dfc298b82bbedb123e5cfa12762',
    'fb3868da9a6068c218e347e9ba52ce23168b7a23fb1afbfbee9f2273d6fb2665',
    '7a9d852cb7ccaca460e5ccad7254ed64347b7bc3d7a53248dd3a9759ddd7e4e9',
    '6b4d48d6e385d4066cb4c74600fde038aba295ce62a07c67b34966c3b3e03a92',
    'a54125a0d10f92c5733dba169020b7d6a27e167630ef8222404a37f95282837a',
    'dc0b0b9540636538fd56da4549b434a0e3c594fe906352460cef5d6f1eb81166',
    '2967e4e079d9dc6ccaa76d8a3a3fee4869c3517e336e1a2a34c46e053a3d5dae',
    '430769208c6fe9159624a159fb6e6f2115f3859fb6441e27be789fc78b003382',
    '6baace055f117fb791b98fe5d4de3a36290b268722a8d46f464c53cc9117416c',
    '28dcb0fee405098f56d6cd531788d6d1d43dde171e7dad6a9a7ef7b8f0ded329',
    '4db1c8c38657b878cb8ac86dd47d13e8c93174de2d6bf2a4627809e32567f443',
    '1f4e85dc303e3f35409dddcfa0b6f43cd5bce759ab13fec95009ccd0aeb64875',
    '58af0584df359254d5111400259f5694cbc007356eb847ff010519a21236ce48',
    'cd6b000ea29b3f031293975a7263024ad6084877cfd6e36d57f80e12806e298d',
    '165043f5fafbea9d268d4bd321e17b8007b223db3a86af0cbda4ff3731bdd36c',
    '86a4e204c1650883ecb7065bbf18897eb9a2e0d7777903488a94d0ba8a5a8f32',
    '9b09307dee5a40760a9a43765869a9d442a35adaecc250aabd88ac4ef0b7f556',
    'af7a419eadab710a7e755bbdb887b4de01a17cb8839478af06a7e30e7d072891',
    '75b3e06cbcde536b00f812d23e2799a9cab64c94e22013a562031d3f32c3ce04',
    'da6938f57f8beb67f9236e42fae7f285a7c2fb20c29aeb446e197dc8700f0a2a',
    '8733bd24d6ae47eb6bf6ea8de7d1596ca355b3c8b7543d27a0e8ba76f23886b4',
    'b567ed0b41a88e3254f60c0a47e67d5335e0a8d6e67262cb1db26cac2a19c346',
    '1c49ea24b7d739048c242296b42c393de6adfa904f16d80d94a45f447b9239cd',
    '92e66d687779352d946372e42193cf21d18f2d52fc402983472024aae582482c',
    '1e6bc385d5b2222be5b7f5c9e2f480881719b3e5ddab9afcda61eca34cc0eb58',
    '105efbbd3a55c9b13716f4ccccf7bb83ec1b134a9b80a4faae1e90ce4a6dd19e',
}


def is_excluded(name):
    if has_personal_name(name):
        return True
    normalized = re.sub(r'[\W_]+', ' ', name.lower(), flags=re.UNICODE)
    return bool(re.search(
        r'\bраспределени[еяию]\s+(?:(?:по|на)\s+(?:команд\w*|групп\w*)|групп\w*\s+для\s+курс\w*)\b',
        normalized))


def has_personal_name(text):
    return bool(re.search(r'калошкин|kaloshkin', text, re.I))


def inspect_content(path):
    """Return (surname_found, inspection_error); never silently pass unreadable files."""
    try:
        with path.open('rb') as stream:
            header = stream.read(1024)
        if b'%PDF-' in header:
            result = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(path), '-'],
                                    capture_output=True, timeout=120, check=True)
            text = result.stdout.decode('utf-8', errors='replace')
            if not text.strip():
                return False, 'PDF has no extractable text; OCR required'
            return has_personal_name(text), None
        if zipfile.is_zipfile(path):
            texts = []
            with zipfile.ZipFile(path) as archive:
                for member in archive.infolist():
                    if member.filename.lower().endswith(('.xml', '.rels', '.txt', '.csv', '.py')):
                        if member.file_size > 50 * 1024 * 1024:
                            return False, 'Large embedded text requires review'
                        raw = archive.read(member).decode('utf-8', errors='replace')
                        texts.append(html.unescape(re.sub(r'<[^>]+>', '', raw)))
            if not texts:
                return False, 'Archive has no supported text entries'
            return has_personal_name('\n'.join(texts)), None
        if path.suffix.lower() in {'.txt', '.csv', '.tsv', '.py', '.json', '.md', '.html'}:
            data = path.read_bytes()
            for encoding in ('utf-8-sig', 'utf-16', 'cp1251'):
                try:
                    if has_personal_name(data.decode(encoding)):
                        return True, None
                except UnicodeError:
                    continue
            return False, None
        return False, 'Unsupported file format for content inspection'
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError):
        return False, 'Content inspection failed'
