"""Offline converter vectors. Supply the two pinned canfuel roots in date order."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

FILES = "compute.c compute.h config.h decode.c decode.h divconst.h fastmul.h main.c txframes.c txframes.h".split()
DIGESTS = (
    "b7793020c1f1d192c2bb6ac23e78d7ddb383bf47ec7046aa8b8b7c919b4f7f3c",
    "129eb1a7a486dda4b1d7d5d09bab1b5b20b8cee13d6fec6749e9ce3316cd118d",
)
HARNESS = r"""
#include <assert.h>
#include <stdio.h>
static unsigned checks;
#define check(x) do { checks++; assert(x); } while(0)
#include <string.h>
#include "txframes.h"

static decode_state_t s;
static compute_t c;
static tx_values_t v;
static uint8_t o[8];
typedef uint8_t byte;
#define RX(id, ...) check(decode_frame(&s,id,(byte[8]){__VA_ARGS__},8))
#define TEL(time, ...) do {RX(0x6B0,__VA_ARGS__); compute_on_tel(&c,&s,time);} while(0)
#define EXPECT(...) check(memcmp(o,(byte[8]){__VA_ARGS__},8)==0)

static void fuel(unsigned t) {
    RX(0x480,0);
    compute_on_fuel(&c,&s,t);
}
static unsigned config(unsigned t) {
    txframes_gather_knock(&v,&c,t);
    decode_cyl_age(&s,t);
    txframes_knock(&v,&s,o);
    return o[5]*256u+o[6];
}
static unsigned learn(unsigned t) {
    txframes_gather_health(&v,&c,&s,t);
    txframes_health(&v,o);
    return o[6];
}
static void status(unsigned t, byte flags, byte number, byte first, int corrupt) {
    byte a[8]={flags,6,first,first==130?136:138,134,128,number,0};
    unsigned r=0;
    for(int i=0;i<7;i++) {
        r ^= a[i];
        for(int j=0;j<8;j++) r=(r<<1)^((r&128)?0x107:0);
    }
    a[7]=r^corrupt;
    check(decode_frame(&s,0x6B2,a,8));
    decode_cyl_seen(&s,t);
}

int main(void) {
    decode_init(&s);
    compute_init(&c);
    check(config(0)==0 && learn(0)==0);
    txframes_air(&c,&s,0,o); EXPECT(0);
    txframes_gather_rough(&v,&c,0); txframes_rough(&v,o);
    EXPECT(128,0,128,0,128,0,128,0);
    txframes_gather_lambda(&v,&c,0); txframes_lambda(&v,o);
    check(o[0]==128 && o[1]==0 && o[2]==0 && !(o[7]&2));
    check(!decode_frame(&s,0x6B3,(byte[8]){0},8));
    RX(0x280,0,0,128,12); check(decode_rpm(&s)==800);
    fuel(0);
    TEL(0,0,0,1,0,255,64,50);
    txframes_air(&c,&s,0,o); EXPECT(0);
    RX(0x6B1,0,52,18,0,0,40,80);
    RX(0x6B1,1,16,39,200,101);
    RX(0x6B1,5,0,255,7);
    txframes_air(&c,&s,0,o); EXPECT(18,53,41,175,51,0,1,201);
    RX(0x6B1,5,1,0,0x12,0x40);
    for(int i=0;i<8;i++) if(i%4>=2) {RX(0x6B1,i,99);}
    txframes_air(&c,&s,0,o); EXPECT(18,53,41,175,51,4,217,201);
    TEL(10,1,0,2,128,0,120,254,127);
    TEL(20,2,1,3,4,2,0,129,100);
    TEL(30,3,0,0,0,0,0,128,150);
    TEL(60,6,1,4,4,2,0,129,100);
    TEL(70,7,1,3,4,2,0,128,150);
    compute_tel_lambda(&c);
    txframes_gather_lambda(&v,&c,70); txframes_lambda(&v,o);
    check(!memcmp(o,(byte[7]){0,128,101,151,127,128,121},7) && (o[7]&2));
    compute_tel_second(&c,&s);
    check(learn(140)==11 && o[5]==51);
    txframes_gather_rough(&v,&c,240); txframes_rough(&v,o);
    EXPECT(0,100,0,50,255,156,0,200);
    txframes_gather_misf(&v,&c,340); txframes_misf(&v,o);
    EXPECT(2,3,4,5,2,3,4,5);
    check(config(440)==0 && o[4]==2);
    txframes_air(&c,&s,500,o); EXPECT(18,53,41,175,51,4,217,201);
    txframes_air(&c,&s,501,o); EXPECT(0);
    fuel(501);
    txframes_air(&c,&s,570,o); EXPECT(18,53,41,175,51,4,217,201);
    txframes_air(&c,&s,571,o); EXPECT(0);
    check(learn(571)==0);
    TEL(600,8,0,1,0,255,64,50);
    compute_tel_lambda(&c);
    txframes_air(&c,&s,600,o); EXPECT(18,53,41,175,51,4,217,201);
    txframes_gather_lambda(&v,&c,600); txframes_lambda(&v,o);
    check(o[1]==128 && o[2]==101 && o[3]==151);

    decode_init(&s);
    compute_init(&c);
    status(0,0x60,0,130,0);
    check(config(0)==0);
    status(160,0x6C,1,130,0);
    check(config(440)==7536 && learn(440)==0 && s.cyl_num==1);
    /* Slot 7 precedes slot 22. Refresh both non-status heartbeats. */
    fuel(1130); TEL(1130,0,0,0,0,0,64,50);
    compute_tel_second(&c,&s);
    check(learn(1140)==12);
    check(config(1440)==0 && learn(1440)==11);
    status(1600,0x60,1,128,0);
    status(2100,0x60,1,128,0);
    check(config(2600)==5556 && config(2601)==0);
    status(2700,0x60,1,128,0);
    status(3201,0x60,1,128,0);
    check(config(3201)==0);
    status(3361,0x60,1,128,0);
    check(config(3361)==5556);
    status(3521,0x60,1,128,1);
    check(config(3521)==0);
    status(3681,0x60,1,133,0);
    check(s.cyl_n==0);
    for(int i=0;i<4;i++) {
        unsigned t=4000+320*i;
        status(t,0x60+i,1,128,0);
        status(t+160,0x60+i,1,128,0);
        fuel(t+160); TEL(t+160,0,0,0,0,0,64,50);
        compute_tel_second(&c,&s);
        check(config(t+160)==5556 && learn(t+160)==11+(i==0));
    }
    printf("%u checks passed including input decoding\n",checks);
    return 0;
}
"""


def run(root, digest):
    files = [root / "src" / name for name in FILES] + [root / "test/test_cylconfig.c"]
    data = [p.read_bytes() for p in files]
    if hashlib.sha256(b"".join(data)).hexdigest() != digest:
        raise ValueError(f"Unexpected converter files in {root}")
    with tempfile.TemporaryDirectory() as tmp:
        for name, blob in zip(FILES, data):
            if name != "main.c":
                (Path(tmp) / name).write_bytes(blob)
        subprocess.run(["cc", "-std=c99", "-O0", "compute.c", "decode.c", "txframes.c",
                        "-x", "c", "-", "-o", "check"], cwd=tmp, input=HARNESS,
                       text=True, check=True)
        subprocess.run(["./check"], cwd=tmp, check=True)



if __name__ == "__main__":
    for directory, expected in zip(sys.argv[1:], DIGESTS, strict=True):
        run(Path(directory), expected)
