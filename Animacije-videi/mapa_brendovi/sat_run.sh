#!/bin/bash
# satelitski mozaik za jednu zemlju: izbor scena + spajanje
cd ~/Animacije-videi/$1/sat && export AWS_NO_SIGN_REQUEST=YES CURL_CA_BUNDLE=/root/.ccr/ca-bundle.crt && ~/.animacije/venv/bin/python izbor.py && ~/.animacije/venv/bin/python mozaik2.py 2>&1 | grep -v "^ok" | tail -2
