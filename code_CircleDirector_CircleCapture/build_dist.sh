mytag=`git tag | grep Tools | sort | tail -1`
echo "latest committed tools tag is ${mytag}; type 'Yes' (case sensitive) to continue"
read -r line
echo "you typed '${line}'"

if [[ "${line}" == "Yes" ]]; then
  # remove any old build traces
  rm -Rf CircleCapture.build CircleCapture.dist CircleDirector.build CircleDirector.dist &> /def/null

  # compile both python scripts for Windows in standalone, not onefile
  python -m nuitka --mode=standalone --enable-plugin=tk-inter --windows-console-mode=disable --assume-yes-for-downloads CircleDirector.py
  python -m nuitka --mode=standalone --enable-plugin=tk-inter --windows-console-mode=disable --assume-yes-for-downloads CircleCapture.py

  # copy CircleDirector.exe to CircleCapture.dist; they both use the same libraries
  cp -p CircleDirector.dist/CircleDirector.exe CircleCapture.dist

  # copy the license files, readme, and *.py
  cp -p ../LICENSE CircleCapture.dist
  cp -p ../THIRD-PARTY-NOTICES.txt CircleCapture.dist
  cp -p README.md CircleCapture.dist
  cp -p CircleCapture.py CircleCapture.dist
  cp -p CircleDirector.py CircleCapture.dist
  echo " " >> CircleCapture.dist/README.md
  echo "git tag ${mytag}" >> CircleCapture.dist/README.md
  echo " " >> CircleCapture.dist/README.md
fi


