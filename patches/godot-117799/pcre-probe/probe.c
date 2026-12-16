#define PCRE2_CODE_UNIT_WIDTH 32
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "pcre2.h"
static void to32(const char *s, PCRE2_UCHAR32 *o){ while(*s) *o++=(unsigned char)*s++; *o=0; }
int main(void){
  const char *pats[]={"(?<=^.{0,3})a","(?<=^.{0,255})a","(?<=^.{0,256})a","(?<=^.{0,255}.{0,1})a","(?<=^.{0,})a","(?<=^.*)a",
                      "a(?=.{0,3}$)","a(?=.{0,255}$)","a(?=.{0,256}$)","a(?=.{0,1000}$)","a(?=.{0,}$)",0};
  PCRE2_UCHAR32 subj[64]; to32("abcda",subj);
  for(int i=0;pats[i];i++){
    PCRE2_UCHAR32 p[128]; to32(pats[i],p); int err; PCRE2_SIZE off;
    pcre2_code *c=pcre2_compile(p,strlen(pats[i]),PCRE2_DUPNAMES,&err,&off,NULL);
    if(!c){ PCRE2_UCHAR32 b[256]; pcre2_get_error_message(err,b,256); char a[256]; int k=0; while(b[k]&&k<255){a[k]=(char)b[k];k++;} a[k]=0;
      printf("%-24s compile error %d at %zu: %s\n",pats[i],err,off,a); continue; }
    pcre2_match_data *m=pcre2_match_data_create_from_pattern(c,NULL);
    int r=pcre2_match(c,subj,5,0,0,m,NULL);
    PCRE2_SIZE *ov=pcre2_get_ovector_pointer(m);
    if(r>=0) printf("%-24s match at %zu\n",pats[i],ov[0]); else printf("%-24s no match (rc %d)\n",pats[i],r);
    pcre2_match_data_free(m); pcre2_code_free(c);
  }
}
