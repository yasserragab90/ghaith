#!/usr/bin/env python3
"""The storefront at the root is v9, copied so it stands on its own.

The version folders stay where they are as archives; this copies v9's page and
its img/ and fonts/ to the repo root so /ghaith/ opens the current build.
"""
import os, shutil

D = '/workspace/ghaith'
for d in ('img', 'fonts'):
    dst = os.path.join(D, d)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(D, 'v9', d), dst)
shutil.copyfile(os.path.join(D, 'v9', 'index.html'), os.path.join(D, 'index.html'))
print('root: index.html', os.path.getsize(os.path.join(D, 'index.html')))
print('root: img', len(os.listdir(os.path.join(D, 'img'))), 'files; fonts',
      len(os.listdir(os.path.join(D, 'fonts'))), 'files')
