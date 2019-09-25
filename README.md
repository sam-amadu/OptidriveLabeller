# Labelling tool
    
 ## Start
 There are three ways to start the application.
  1. Go into the source directory and start using python main.py (or your IDE of choice)
  2. execute main.exe using a double clock
  3. execute main.exe on the commandline 
     'main.exe \<source directory> \<target directory> \<list of classes>'
            
 ## Note
 For the tool to work a few things have to be considered. 
 - There hast to be at least 1 class
 - Network directories have to be mounted to be readable
        
        
 ## Build
  To build the tool from source the PyQt5/Qt library has to be in the path.
  Then PyInstaller can be used to build the EXE file:
  
    - pyinstaller --onefile main.py