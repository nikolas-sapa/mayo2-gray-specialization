#!/usr/bin/env python3
"""Prototype Gray-code incremental specialization for quadratic maps over GF(16)."""
import random

# GF(16) with x^4 + x + 1 (0x13)
MOD = 0x13
def gf_mul(a,b):
    r=0
    while b:
        if b&1: r ^= a
        b >>= 1
        a <<= 1
        if a & 0x10: a ^= MOD
    return r & 0xF
def gf_sq(a): return gf_mul(a,a)

MUL = [[gf_mul(a,b) for b in range(16)] for a in range(16)]

def random_map(M, N, rng):
    # Upper-triangular A[l][i][j] for i<=j; linear b[l][i]; constant c[l]
    A = [[[0]*N for _ in range(N)] for _ in range(M)]
    b = [[0]*N for _ in range(M)]
    c = [0]*M
    for l in range(M):
        for i in range(N):
            b[l][i] = rng.randrange(16)
            for j in range(i,N):
                A[l][i][j] = rng.randrange(16)
        c[l] = rng.randrange(16)
    return A,b,c

def from_scratch(A,b,c, fixed, g, N, M):
    fixed_set=set(fixed)
    free=[i for i in range(N) if i not in fixed_set]
    # linear coeffs for free vars, constant; quadratic on free unchanged
    L=[[0]*len(free) for _ in range(M)]
    const=[0]*M
    for l in range(M):
        val=c[l]
        # constant from fixed
        for ii,i in enumerate(fixed):
            gi=g[ii]
            val ^= MUL[b[l][i]][gi]
            val ^= MUL[A[l][i][i]][gf_sq(gi)]
            for jj in range(ii+1,len(fixed)):
                j=fixed[jj]; gj=g[jj]
                val ^= MUL[A[l][i][j]][gf_mul(gi,gj)]
        const[l]=val
        for fi,f in enumerate(free):
            lv=b[l][f]
            for ii,i in enumerate(fixed):
                gi=g[ii]
                # coefficient of x_f from A[f,i] or A[i,f]
                a = A[l][f][i] if f<=i else A[l][i][f]
                lv ^= MUL[a][gi]
            L[l][fi]=lv
    return L,const,free

def incremental(A,b,c, fixed, N, M):
    # initial g=0; specialized linear=b[free], const=c
    fixed_set=set(fixed); free=[i for i in range(N) if i not in fixed_set]
    L=[[b[l][f] for f in free] for l in range(M)]
    const=c[:]
    # gradient grad[l][t] = b[l][i_t] + sum_{u != t} (A[i_t,i_u]+A[i_u,i_t]) g_u; initially b
    # we'll maintain per l,t index in fixed
    grad=[[b[l][i] for i in fixed] for l in range(M)]
    # precompute cross coeff B[l][t][u] = A[i_t,i_u] or A[i_u,i_t]
    def cross(l,i,j):
        return A[l][i][j] if i<=j else A[l][j][i]
    return L,const,grad,free,cross

def update_one(A,L,const,grad,free,fixed,cross,l,idx_i,delta):
    # flip fixed coordinate idx_i by delta (basis element)
    i=fixed[idx_i]
    # linear free coefficients
    for fi,f in enumerate(free):
        L[l][fi] ^= MUL[cross(l,f,i)][delta]
    # constant and gradients
    oldg=grad[l][idx_i]
    const[l] ^= MUL[oldg][delta] ^ MUL[A[l][i][i]][gf_mul(delta,delta)]
    for idx_t,t in enumerate(fixed):
        if idx_t==idx_i: continue
        grad[l][idx_t] ^= MUL[cross(l,i,t)][delta]
    # grad idx_i unchanged (cross(i,i)=0 in char2)

def gray_code(bits):
    # binary reflected gray code sequence of length 2^bits
    prev=0
    for k in range(1<<bits):
        g=k^(k>>1)
        if k==0:
            yield g, None
        else:
            diff=g^prev
            bit=(diff & -diff).bit_length()-1
            yield g, bit
        prev=g

def test(N=8,M=4,f=3,seed=1):
    rng=random.Random(seed)
    A,b,c=random_map(M,N,rng)
    fixed=list(range(N-f,N))  # last f coordinates
    L,const,grad,free,cross=incremental(A,b,c,fixed,N,M)
    # enumerate 4-bit Gray code per field coordinate? Use nested Gray over f*4 bits.
    # State g per fixed coordinate, 4 bits. Flips one bit at a time.
    g=[0]*f
    bits=f*4
    checked=0
    prev=0
    for step in range(1<<bits):
        code=step^(step>>1)
        if step>0:
            diff=code^prev
            bit=(diff & -diff).bit_length()-1
            coord=bit//4
            basis=1<<(bit%4)
            # update all equations for this flip
            for l in range(M):
                update_one(A,L,const,grad,free,fixed,cross,l,coord,basis)
            g[coord] ^= basis
        # verify against from-scratch
        L2,c2,_=from_scratch(A,b,c,fixed,g,N,M)
        if L!=L2 or const!=c2:
            print('MISMATCH at step',step,'g',g)
            return False
        checked+=1
        prev=code
    print('OK',checked,'assignments')
    return True

def test_nested(N=10, M=3, sets=((6,7,8,9),(5,6,7,8,9),(4,5,6,7,8,9)), steps=500, seed=2):
    rng=random.Random(seed)
    A,b,c=random_map(M,N,rng)
    states=[]
    for fixed in sets:
        fixed=list(fixed)
        L,const,grad,free,cross=incremental(A,b,c,fixed,N,M)
        states.append([fixed,free,cross,L,const,grad])
    union=sorted(set().union(*[set(s) for s in sets]))
    g={i:0 for i in union}
    for step in range(steps):
        if step>0:
            bit=rng.randrange(len(union)*4)
            coord=union[bit//4]
            basis=1<<(bit%4)
            g[coord]^=basis
            for st in states:
                fixed,free,cross,L,const,grad=st
                if coord in fixed:
                    idx=fixed.index(coord)
                    for l in range(M):
                        update_one(A,L,const,grad,free,fixed,cross,l,idx,basis)
        for fixed,free,cross,L,const,grad in states:
            L2,c2,_=from_scratch(A,b,c,fixed,[g[i] for i in fixed],N,M)
            if L!=L2 or const!=c2:
                print('NESTED MISMATCH',step,fixed)
                return False
    print('NESTED OK',steps,'steps')
    return True

if __name__=='__main__':
    assert test()
    assert test_nested()
