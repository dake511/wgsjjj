import io,json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(io.open(r'F:\ds\tmp\gh-spiders\WBOX.json',encoding='utf-8'))
for s in d.get('sites',[]):
    if s.get('key')=='dsx':
        print(json.dumps(s, ensure_ascii=False, indent=2))
print()
print('顶层键:', list(d.keys()))
print('是否有 md5 字段:', 'md5' in json.dumps(d).lower())
