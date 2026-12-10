import math, json
C,S=math.cos(math.pi/6),0.5
def P(x,y,z,ox=100,oy=100): return (round(ox+(x-y)*C,1), round(oy+(x+y)*S-z,1))
def L(a,b): return f"M{a[0]} {a[1]}L{b[0]} {b[1]}"
def caixa(x0,y0,z0,a,b,c):
    v=lambda x,y,z:P(x0+x,y0+y,z0+z)
    vis=[(v(0,0,c),v(a,0,c)),(v(a,0,c),v(a,b,c)),(v(a,b,c),v(0,b,c)),(v(0,b,c),v(0,0,c)),
         (v(a,0,0),v(a,0,c)),(v(a,b,0),v(a,b,c)),(v(0,b,0),v(0,b,c)),
         (v(a,0,0),v(a,b,0)),(v(a,b,0),v(0,b,0))]
    hid=[(v(0,0,0),v(a,0,0)),(v(0,0,0),v(0,b,0)),(v(0,0,0),v(0,0,c))]
    return [L(*e) for e in vis],[L(*e) for e in hid]
def svg(solid,dash,vb=None):
    out=[]
    for i,d in enumerate(solid): out.append(f'<path class="t" style="--i:{i}" d="{d}"/>')
    for i,d in enumerate(dash): out.append(f'<path class="g" style="--i:{i}" d="{d}"/>')
    import re as _re
    nums=[float(n) for d in solid+dash for n in _re.findall(r'-?\d+\.?\d*', d.replace('A',' ').replace('M',' ').replace('L',' '))]
    xs,ys=nums[0::2],nums[1::2]
    cx_,cy_=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    lado=max(max(xs)-min(xs),max(ys)-min(ys))*1.08
    vb=vb or f"{cx_-lado/2:.1f} {cy_-lado/2:.1f} {lado:.1f} {lado:.1f}"
    return '<svg viewBox="'+vb+'" fill="none" stroke="currentColor" stroke-width="1" vector-effect="non-scaling-stroke" aria-hidden="true">'+''.join(out)+'</svg>'

# 01 Marca: círculo, losango, eixos e diagonais tracejados
cx,cy,r=100,100,62
circ=f"M{cx} {cy-r}A{r} {r} 0 1 1 {cx-0.01} {cy-r}"
los=f"M{cx} {cy-44}L{cx+44} {cy}L{cx} {cy+44}L{cx-44} {cy}Z"
est="M100 84L104.5 95.5L116 100L104.5 104.5L100 116L95.5 104.5L84 100L95.5 95.5Z"
circ2=f"M{cx} {cy-22}A22 22 0 1 1 {cx-0.01} {cy-22}"
marca=svg([circ,los,est],[f"M{cx-r} {cy}L{cx+r} {cy}",f"M{cx} {cy-r}L{cx} {cy+r}",f"M{cx-44} {cy-44}L{cx+44} {cy+44}",f"M{cx+44} {cy-44}L{cx-44} {cy+44}",circ2],vb="34 34 132 132")

# 02 Sites: página em 3D com os blocos do layout em cima
sol,das=caixa(-44,-44,-24,88,88,6)
for bx in [(-40,-40,-18,80,18,8),(-40,-16,-18,40,52,20),(6,-16,-18,34,24,12),(6,14,-18,34,22,5)]:
    s1,h1=caixa(*bx); sol+=s1; das+=h1
sites=svg(sol,das)

# 03 Produto: celular em pé com componentes flutuando
sol,das=caixa(-30,-4,-52,52,8,104)
f=lambda x,z:P(x,4,z)
sol+=[L(f(-25,-44),f(17,-44)),L(f(17,-44),f(17,44)),L(f(17,44),f(-25,44)),L(f(-25,44),f(-25,-44))]
for bx,alvo in [((30,-22,10,34,16,4),(17,22)),((30,-14,-26,26,16,4),(17,-14))]:
    s1,h1=caixa(*bx); sol+=s1; das+=h1
    x0,y0,z0=bx[0],bx[1],bx[2]
    das.append(L(P(x0,y0+bx[4],z0+2),f(alvo[0],alvo[1])))
produto=svg(sol,das)
json.dump({'marca':marca,'sites':sites,'produto':produto},open('icones.json','w'))
open('teste.html','w').write('<body style="background:#121211;color:#f3f2ef;display:flex;gap:40px">'+''.join(f'<div style="width:240px">{x}</div>' for x in [marca,sites,produto]))
print(len(marca),len(sites),len(produto))
