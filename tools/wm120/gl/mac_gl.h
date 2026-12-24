#pragma once
#include <OpenGL/gl3.h>
#include <string>
static inline void shimStorage3D(GLenum t,GLsizei lv,GLenum f,GLsizei w,GLsizei h,GLsizei d){ for(int i=0;i<lv;i++)glTexImage3D(t,i,f,w>>i,h>>i,d,0,f==GL_RGBA8UI?GL_RGBA_INTEGER:GL_RGBA,GL_UNSIGNED_BYTE,nullptr); glTexParameteri(t,GL_TEXTURE_MAX_LEVEL,lv-1);}
static inline void shimSource(GLuint id,GLsizei,const char*const*s,const GLint*n){ std::string q(s[0],n?n[0]:strlen(s[0])); size_t p=q.find("#version 320 es"); if(p!=std::string::npos)q.replace(p,15,"#version 410 core"); const char*c=q.c_str(); GLint l=q.size(); glShaderSource(id,1,&c,&l);}
#define glTexStorage3D shimStorage3D
#ifndef SHIM_RAW
#define glShaderSource shimSource
#endif
#define GL_COMPUTE_SHADER 0x91B9
#ifdef GLCK
#include "glck.h"
#endif
