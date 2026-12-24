#include <unistd.h>
#include <mach-o/dyld.h>
#include <libgen.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    char path[PATH_MAX], python[PATH_MAX];
    uint32_t n = sizeof(path);
    if (_NSGetExecutablePath(path,&n) || chdir(dirname(path)) || chdir("../Resources")) return 1;
    snprintf(python,sizeof(python),"%s/.local/share/uv/python/cpython-3.13-macos-aarch64-none/bin/python3",getenv("HOME"));
    execl(python, python, "-IB", "launcher_v2.2.py", (char *)NULL);
    return 1;
}
