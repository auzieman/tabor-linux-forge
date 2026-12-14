/* Temporary LD_PRELOAD diagnostic: retain callers when stack protection fires. */
#define _GNU_SOURCE
#include <execinfo.h>
#include <stdlib.h>
#include <unistd.h>

__attribute__((noreturn, no_stack_protector)) void __stack_chk_fail(void)
{
    static const char message[] = "Tabor stack-check backtrace:\n";
    void *frames[48];
    int count = backtrace(frames, 48);
    (void)write(STDERR_FILENO, message, sizeof(message) - 1);
    backtrace_symbols_fd(frames, count, STDERR_FILENO);
    abort();
}
