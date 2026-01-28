from cx_Freeze import setup, Executable

# Dependencies
build_exe_options = {
    "packages": ["app", "core", "utils"],
    "includes": ["tkinter"],
    "include_files": [("models/", "models/"), ("data/", "data/")],
    "excludes": ["tkinter.test"]
}

setup(
    name="IdentiFace",
    version="1.0",
    description="Face Recognition Application",
    options={"build_exe": build_exe_options},
    executables=[Executable("main.py", base="Win32GUI")]
)