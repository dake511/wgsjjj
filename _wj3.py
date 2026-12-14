import io,sys
sys.stdout.reconfigure(encoding='utf-8')
L=io.open(r'F:\ds\tmp\gh-spiders\WBOX.json',encoding='utf-8').read().splitlines()
print('line2:', L[1])
