import http.cookiejar, pathlib, re, shutil, urllib.request
root=pathlib.Path(__file__).parent
src=root/'geralt2'
out=root/'static-export'
out.mkdir(exist_ok=True)
for d in ('css','js','images'):
    shutil.copytree(src/d,out/d,dirs_exist_ok=True)
base='http://127.0.0.1:8087/'
for lang in ('ru','en'):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    opener.open(base+'?lang='+lang).read()
    target=out/lang
    target.mkdir(exist_ok=True)
    for page in ('index','about','gallery','world'):
        html=opener.open(base+page+'.php').read().decode('utf-8')
        html=re.sub(r'(["\'])\?lang=(ru|en)\1',lambda m:m.group(1)+'../'+m.group(2)+'/'+page+'.html'+m.group(1),html)
        html=re.sub(r'(["\'])((?:index|about|gallery|world)\.php)(#[^"\']*)?\1',lambda m:m.group(1)+m.group(2).replace('.php','.html')+(m.group(3) or '')+m.group(1),html)
        html=re.sub(r'(["\'])(css|js|images)/',r'\1../\2/',html)
        (target/(page+'.html')).write_text(html,encoding='utf-8')
shutil.copyfile(out/'ru'/'index.html',out/'index.html')
(out/'_redirects').write_text('/about.php /ru/about.html 301\n/gallery.php /ru/gallery.html 301\n/world.php /ru/world.html 301\n/index.php /ru/index.html 301\n',encoding='utf-8')
