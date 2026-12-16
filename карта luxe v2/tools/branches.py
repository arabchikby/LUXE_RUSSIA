"""District banks, depot canopies and club exteriors."""

def branch(m,p,quad,variant,w,H,accent):
    for s in [-1,1]:
        if variant=='alfa':
            p(s*(w/2-1.28),-10.55,0,2.16,1.32,H+1.25,'b92529',True)
            for i in range(4):p(s*(w/2-2.09+.55*i),-11.28,.53,.088,.24,H+.43,'842828')
            p(s*(w/2-1.31),-10.56,H+1.25,2.49,1.61,.18,'3e4645')
        elif variant=='vtb':
            for j in range(5):
                p(s*12.79,-10.65,H-.5-j*3.65,14.63,.93,.57,'d3d9dc')
                p(s*12.79,-11.14,H-.51-j*3.65,14.63,.132,.118,'579fd2')
            for j in range(3):
                p(s*4.64,-10.98,H-3+j*1.37,1.26,.42,1.35,'184177')
        elif variant=='tbank':
            for j in range(10):
                p(s*(6.14+j*1.25),-10.76,.12,.25,.97,H+.64,'414749')
            p(s*11.77,-10.84,H+.47,12.53,1.65,.4,'eabd26')
        elif variant in ('ozon','taxiriver'):
            # Glazed pavilion with a low overhang.
            p(s*(w*.25+2.8),-11.44,3.69,w/2-5.5,3.14,.48,accent,True)
            for j in range(3):
                p(s*(6.67+j*(3.06 if variant=="taxiriver" else 4.46)),-12.62,.04,.28,.28,3.67,'d0d6d5',True)
            p(s*10.87,-13.08,3.81,10.63,.137,.17,'bc417c' if variant=='ozon' else 'f3dcab')
        elif variant in ('psb','taxidock','garage','pier'):
            p(s*(w/2-.59),-10.68,0,1.26,1.38,H+.99,'353b40',True)
            for j in range(3):
                p(s*12.39,-10.65,H-.77+j*.27,13.47,.58,.136,'e17a3a' if variant=='psb' else '43494a')
            if variant!='psb':
                p(s*12.06,-11.28,4.23,12.85,2.57,.19,'363b3e',True)
                for j in range(9):
                    p(s*12.12,-10.83,.42+j*.41,11.84,.083,.06,'636669')
        elif variant in ('mts','clubhouse'):
            for j in range(3):
                p(s*(6.25+j*3.91),-10.48,0,.57,.85,H+.19,'d3c8b8' if variant=='mts' else '483b32',True)
            p(s*10.28,-10.64,3.96,9.6,.69,.55,accent)
        if variant in ('alfa','vtb','mts','taxidock','garage'):
            p(s*(w*.25+2.76),-10.69,H+.4,w/2-5.39,1.72,.37,accent)
    if variant in ('taxiriver','clubhouse','mts'):
        # Shallow pitched roof with closed gables.
        a,b=w/2+.74,10.96
        z=H+3.88
        h=z+3.33
        tint='56656b' if variant!='clubhouse' else '824e43'
        quad(m,(-a,-b,z),(a,-b,z),(a,0,h),(-a,0,h),tint,0)
        quad(m,(-a,0,h),(a,0,h),(a,b,z),(-a,b,z),tint,0)
        for s in (-1,1):
            quad(m,(s*a,-s*b,z),(s*a,s*b,z),(s*a,.06*s,h),(s*a,-.06*s,h),'e5d5b6',0)
            p(0,s*b,z-3.22,a*2,.25,.31,'414748')
        p(0,0,h-3.08,a*2,.34,.19,'43474a')
    if variant=='pier':
        for j in range(3):
            p(-10,0,H+.38+1.13*j,10.85,5.98,1.05,'758198',True)
        for j in range(6):p(-14.5+1.8*j,-3.08,H+2.15,1.63,.21,1.27,'55707b')
    if variant=='garage':
        p(0,0,H+.39,11.82,8,2.18,'bb5b39',True)
        p(0,0,H+2.57,12.41,8.53,.17,'43494a',True)
        for j in range(-3,4):p(1.55*j,-4.06,H+.9,1.38,.16,1.43,'425765')

    if variant=='garage':
        # Industrial sawtooth roof and inset workshop glazing.
        for j in range(3):
            x=(j-1)*12.6
            z=H+3.44
            quad(m,(x-6.3,-10,z),(x+6.3,-10,z),(x+6.3,-10,z+2.8),(x+5.9,-10,z+2.8),'bb5b39')
            quad(m,(x-6.3,-10,z),(x+5.9,-10,z+2.8),(x+5.9,10,z+2.8),(x-6.3,10,z),'56656b',0)
            p(x+6.1,0,H+.44,.4,20,2.81,'425765',True)
            for k in range(4):
                p(x+1.4+k*1.19,-10.12,H+.67,.94,.21,1.27,'55707b')
    if variant=='pier':
        for s in (-1,1):
            for j in range(3):
                p(s*18.4,-11.28,4.88+j*.74,3.64,.73,.33,'e5b461')
            p(s*19.78,-10.96,0,.76,1.34,H+2.31,'ba7835',True)
        p(0,-10.86,H+1.47,w,.72,.49,'b57636',True)
        for k in range(-9,10):
            p(k*2,-10.87,H+.38,.135,.18,1.09,'ce9852')
    if variant=='clubhouse':
        # Timber gallery, supported above the clear path.
        for s in (-1,1):
            p(s*10.76,-12.19,3.44,9.68,4.59,.33,'624128',True)
            for j in range(4):
                p(s*(6.49+j*2.86),-14.05,0,.33,.34,3.49,'905c3a',True)
            for j in range(20):
                p(s*(6.1+j*.49),-14.27,3.77,.095,.12,1.12,'976635')
            p(s*10.76,-14.27,4.85,9.68,.18,.15,'624128')
            for j in range(3):
                p(s*(7.4+j*3.32),-14.22,2.39,.38,.38,.67,'ffdd98')
