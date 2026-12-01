import sys
F='/tmp/fnt/fontsource-'
faces=[('Great Vibes',400,'normal','great-vibes/files/great-vibes-latin-400-normal'),('Cinzel',400,'normal','cinzel-5.3.0/files/cinzel-latin-400-normal'),('Cinzel',600,'normal','cinzel-5.3.0/files/cinzel-latin-600-normal'),('Cinzel',700,'normal','cinzel-5.3.0/files/cinzel-latin-700-normal'),('Cormorant Garamond',500,'normal','cormorant-garamond-5.3.0/files/cormorant-garamond-latin-500-normal'),('Cormorant Garamond',600,'normal','cormorant-garamond-5.3.0/files/cormorant-garamond-latin-600-normal'),('Cormorant Garamond',700,'normal','cormorant-garamond-5.3.0/files/cormorant-garamond-latin-700-normal'),('Cormorant Garamond',500,'italic','cormorant-garamond-5.3.0/files/cormorant-garamond-latin-500-italic'),('Cormorant Garamond',600,'italic','cormorant-garamond-5.3.0/files/cormorant-garamond-latin-600-italic'),('Amiri',400,'normal','amiri-5.3.0/files/amiri-arabic-400-normal')]
css=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{st};src:url('/_fnt/fontsource-{p}.woff2')}}" for n,w,st,p in faces)
src,dst=sys.argv[1],sys.argv[2]
open(dst,'w').write(open(src).read().replace('<style>','<style>'+css,1))
