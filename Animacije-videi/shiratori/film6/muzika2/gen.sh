#!/bin/bash
cd "$(dirname "$0")"
P=~/.animacije/venv/bin/python; M=~/.animacije/muzika.py
$P $M "tense cinematic thriller, pulsing low strings, taiko drums, ticking percussion, escape chase, minor key, no vocals" 30 n1_bekstvo.wav 11
$P $M "dark suspense drone, deep cello, sparse piano notes, cold winter, ominous, slow, minor key, no vocals" 30 n2_mrak.wav 12
$P $M "warm emotional cinematic piano and strings, hopeful reunion, gentle, major key, no vocals" 30 n3_toplo.wav 13
$P $M "melancholic japanese koto and shakuhachi flute over soft strings, cinematic documentary, sad, slow, no vocals" 30 n4_japan.wav 14
echo GOTOVO
