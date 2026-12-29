/* made by gen.py out of logic.py */
u8 a,b,ra,rb,rc,rx,c0,c1,c2,c3,i,pos,nj,j,bend,want,yaw,turn,g,d,k,ex,ey,c,s,dp,sd,right,q;
static u8 seed(u8);
static u8 rnd(void);
static u8 sum(u8);
static u8 fly_start(void);
static u8 fly_step(void);
static u8 race_start(void);
static u8 race_step(void);
static u8 crowd_start(void);
static u8 crowd_step(void);
static u8 wall(u8, u8);
static u8 go(u8);
static u8 battle_start(void);
static u8 battle_step(void);
static u8 seen(u8);
static u8 seed(u8 a){
    ra=a;
    rb=(u8)(a+7);
    rc=1;
    rx=0;
    return 0;
}

static u8 rnd(void){
    rx=(u8)(rx+1);
    ra=((ra^rc)^rx);
    rb=(u8)(rb+ra);
    rc=((u8)(rc+(rb>>1))^ra);
    return rc;
}

static u8 sum(u8 a){
    c0=(((u8)(c0<<1)|(c0>>7))^a);
    c1=(u8)(c1+c0);
    c2=(((u8)(c2<<1)|(c2>>7))^c1);
    c3=(u8)(c3+c2);
    return 0;
}

static u8 fly_start(void){
    seed(1);
    for(i=(u8)(FN-1);;i--){
        x[i]=(u8)((u8)(XL+8)+(rnd()&XR));
        y[i]=(u8)(1+(rnd()&YR));
        h[i]=0;
        if((rnd()&1)){
            vx[i]=1;
        }
        else{
            vx[i]=255;
        }
        if((rnd()&1)){
            vy[i]=1;
        }
        else{
            vy[i]=255;
        }
        if((i&1)){
            vx[i]=(u8)(vx[i]<<1);
        }
        if(!i){i=255;break;}
    }
    pos=0;
    return 0;
}

static u8 fly_step(void){
    pos=(u8)(pos+2);
    for(i=(u8)(FN-1);;i--){
        a=(u8)(x[i]+vx[i]);
        if((a<XL)){
            a=XL;
            vx[i]=(u8)(-vx[i]);
        }
        else{
            if((a>=XH)){
                a=XH;
                vx[i]=(u8)(-vx[i]);
            }
        }
        x[i]=a;
        if(((i^step)&1)){
            a=(u8)(y[i]+vy[i]);
            if(((a==0)||(a>=YH))){
                vy[i]=(u8)(-vy[i]);
            }
            else{
                y[i]=a;
            }
        }
        if((h[i]!=0)){
            h[i]=(u8)(h[i]-1);
        }
        if(!i){i=255;break;}
    }
    nj=(u8)(nj+1);
    if((nj>=FN)){
        nj=0;
    }
    j=nj;
    a=x[j];
    b=y[j];
    for(i=(u8)(FN-1);;i--){
        if(((i!=j)&&(h[i]==0)&&((u8)((u8)(x[i]-a)+HX)<(u8)(HX+HX))&&((u8)((u8)(y[i]-b)+HY)<(u8)(HY+HY)))){
            h[i]=6;
            h[j]=6;
            vx[i]=(u8)(-vx[i]);
            vy[j]=(u8)(-vy[j]);
        }
        if(!i){i=255;break;}
    }
    return 0;
}

static u8 race_start(void){
    seed(2);
    bend=128;
    want=128;
    pos=0;
    a=20;
    for(i=(u8)(NC-1);;i--){
        y[i]=a;
        a=(u8)(a+(u8)(256/NC));
        x[i]=(u8)(128+LANE[(i&3)]);
        vx[i]=0;
        vy[i]=(u8)(1+(i&1));
        h[i]=0;
        if(!i){i=255;break;}
    }
    return 0;
}

static u8 race_step(void){
    pos=(u8)(pos+3);
    if(((step&31)==0)){
        want=(u8)(64+(rnd()&127));
    }
    if((bend<want)){
        bend=(u8)(bend+1);
    }
    else{
        if((bend!=want)){
            bend=(u8)(bend-1);
        }
    }
    for(i=(u8)(NC-1);;i--){
        a=(u8)(y[i]-vy[i]);
        if((a<4)){
            a=250;
            vy[i]=(u8)(1+(rnd()&1));
            x[i]=(u8)(128+LANE[(rnd()&3)]);
        }
        y[i]=a;
        if((h[i]!=0)){
            h[i]=(u8)(h[i]-1);
        }
        else{
            if((((u8)(step+(u8)(i<<4))&63)==0)){
                vx[i]=(u8)((rnd()&2)-1);
            }
        }
        a=(u8)(x[i]+vx[i]);
        if((a<88)){
            a=88;
            vx[i]=0;
        }
        else{
            if((a>=168)){
                a=168;
                vx[i]=0;
            }
        }
        x[i]=a;
        if(!i){i=255;break;}
    }
    nj=(u8)(nj+1);
    if((nj>=NC)){
        nj=0;
    }
    j=nj;
    a=y[j];
    b=x[j];
    for(i=(u8)(NC-1);;i--){
        if(((i!=j)&&(h[i]==0)&&((u8)((u8)(y[i]-a)+8)<16)&&((u8)((u8)(x[i]-b)+20)<40))){
            h[i]=12;
            if((x[i]<b)){
                vx[i]=255;
                vx[j]=1;
            }
            else{
                vx[i]=1;
                vx[j]=255;
            }
        }
        if(!i){i=255;break;}
    }
    return 0;
}

static u8 crowd_start(void){
    seed(3);
    for(i=(u8)(CN-1);;i--){
        x[i]=(rnd()&XR);
        vy[i]=rnd();
        h[i]=0;
        if((rnd()&1)){
            vx[i]=1;
        }
        else{
            vx[i]=255;
        }
        if(!i){i=255;break;}
    }
    return 0;
}

static u8 crowd_step(void){
    for(i=(u8)(CN-1);;i--){
        vy[i]=(u8)(vy[i]+1);
        if((((step^i)&SLOW)==0)){
            a=(u8)(x[i]+vx[i]);
            if((a==255)){
                a=(u8)(CWID-1);
            }
            else{
                if((a>=CWID)){
                    a=0;
                }
            }
            x[i]=a;
        }
        if((h[i]!=0)){
            h[i]=(u8)(h[i]-1);
        }
        else{
            if(((vy[i]&63)==5)){
                h[i]=15;
            }
        }
        if(!i){i=255;break;}
    }
    nj=(u8)(nj+1);
    if((nj>=CN)){
        nj=0;
    }
    j=nj;
    a=x[j];
    if((h[j]==0)){
        i=(u8)(j+FL);
        while((i<CN)){
            if((((u8)((u8)(x[i]-a)+MEET)<(u8)(MEET+MEET))&&(h[i]==0))){
                h[i]=15;
                if((x[i]<a)){
                    vx[i]=255;
                    vx[j]=1;
                }
                else{
                    vx[i]=1;
                    vx[j]=255;
                }
            }
            i=(u8)(i+FL);
        }
    }
    return 0;
}

static u8 wall(u8 a, u8 b){
    return maze[((u8)((b&15)<<4)|(a&15))];
}

static u8 go(u8 d){
    a=ph[g];
    b=qh[g];
    if((d==0)){
        if((pl[g]>=88)){
            a=(u8)(a+1);
        }
    }
    else{
        if((d==1)){
            if((ql[g]>=88)){
                b=(u8)(b+1);
            }
        }
        else{
            if((d==2)){
                if((pl[g]<168)){
                    a=(u8)(a-1);
                }
            }
            else{
                if((ql[g]<168)){
                    b=(u8)(b-1);
                }
            }
        }
    }
    if(wall(a,b)){
        return 1;
    }
    if((d==0)){
        a=(u8)(pl[g]+STEP);
        pl[g]=a;
        if((a<STEP)){
            ph[g]=(u8)(ph[g]+1);
        }
    }
    else{
        if((d==1)){
            a=(u8)(ql[g]+STEP);
            ql[g]=a;
            if((a<STEP)){
                qh[g]=(u8)(qh[g]+1);
            }
        }
        else{
            if((d==2)){
                a=pl[g];
                if((a<STEP)){
                    ph[g]=(u8)(ph[g]-1);
                }
                pl[g]=(u8)(a-STEP);
            }
            else{
                a=ql[g];
                if((a<STEP)){
                    qh[g]=(u8)(qh[g]-1);
                }
                ql[g]=(u8)(a-STEP);
            }
        }
    }
    return 0;
}

static u8 battle_start(void){
    seed(4);
    yaw=0;
    turn=0;
    for(g=(u8)((u8)(NR+1)-1);;g--){
        ph[g]=(u8)((u8)(1+g)+(g>>1));
        qh[g]=1;
        pl[g]=128;
        ql[g]=128;
        way[g]=(g&3);
        h[g]=0;
        if(!g){g=255;break;}
    }
    return 0;
}

static u8 battle_step(void){
    if((turn!=0)){
        turn=(u8)(turn-1);
        yaw=((u8)(yaw+1)&31);
    }
    else{
        g=0;
        if(go((yaw>>3))){
            turn=8;
        }
    }
    for(g=1;g<(u8)(NR+1);g=(u8)(g+1)){
        if((h[g]!=0)){
            h[g]=(u8)(h[g]-1);
        }
        else{
            if(go(way[g])){
                way[g]=(rnd()&3);
            }
        }
        if((((u8)(step+(u8)(g<<4))&63)==0)){
            a=ph[0];
            b=qh[0];
            pl[g]=pl[0];
            ql[g]=ql[0];
            d=(yaw>>3);
            way[g]=d;
            h[g]=0;
            for(k=(u8)(3-1);;k--){
                if((d==0)){
                    a=(u8)(a+1);
                }
                else{
                    if((d==1)){
                        b=(u8)(b+1);
                    }
                    else{
                        if((d==2)){
                            a=(u8)(a-1);
                        }
                        else{
                            b=(u8)(b-1);
                        }
                    }
                }
                if(wall(a,b)){
                    break;
                }
                ph[g]=a;
                qh[g]=b;
                if(!k){k=255;break;}
            }
        }
    }
    return 0;
}

static u8 seen(u8 g){
    a=(u8)(ph[g]-ph[0]);
    if(((u8)(a+6)>=13)){
        return 255;
    }
    ex=(u8)((u8)((u8)(a<<4)+(pl[g]>>4))-(pl[0]>>4));
    a=(u8)(qh[g]-qh[0]);
    if(((u8)(a+6)>=13)){
        return 255;
    }
    ey=(u8)((u8)((u8)(a<<4)+(ql[g]>>4))-(ql[0]>>4));
    c=SIN[(u8)(yaw+8)];
    s=SIN[yaw];
    dp=mul(ex,c);
    a=mul(ey,s);
    dp=(u8)(dp+a);
    if((neg(dp)||(dp<3))){
        return 255;
    }
    sd=mul(ey,c);
    a=mul(ex,s);
    sd=(u8)(sd-a);
    right=1;
    if(neg(sd)){
        sd=(u8)(-sd);
        right=0;
    }
    if((sd>=dp)){
        return 255;
    }
    q=0;
    for(k=(u8)(6-1);;k--){
        sd=(u8)(sd<<1);
        q=(u8)(q<<1);
        if((sd>=dp)){
            sd=(u8)(sd-dp);
            q=(u8)(q+1);
        }
        if(!k){k=255;break;}
    }
    return q;
}
