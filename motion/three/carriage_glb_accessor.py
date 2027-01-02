import numpy as np,json,struct,collections
def load(p):
 b=open(p,'rb').read();n,t=struct.unpack_from('<II',b,12);d=json.loads(b[20:20+n]);a=d['accessors'];v=d['bufferViews'];binstart=20+n+8
 def get(i):
  row=a[i];view=v[row['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[row['componentType']];dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[row['type']]
  offset=binstart+view.get('byteOffset',0)+row.get('byteOffset',0);unit=np.dtype(dt).itemsize;stride=view.get('byteStride',unit*dim)
  return np.ndarray((row['count'],dim),dtype=dt,buffer=b,offset=offset,strides=(stride,unit)).copy()
 return d,get
