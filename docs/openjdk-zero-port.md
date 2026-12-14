# OpenJDK Zero candidate for Tabor

Java remains a workstation porting target. Use the Debian OpenJDK 21 source
package and investigate its Zero interpreter (`--with-jvm-variants=zero`),
with GCC14 and the qualified powerpcspe ABI. This is a candidate recipe, not
an accepted target build or runtime result.

The frozen Trixie source metadata includes powerpc, ppc64 and ppc64el, but
not powerpcspe. This is a packaging eligibility gap to investigate, not proof
that a new JVM backend is required. Zero avoids the architecture-specific JIT;
it does not remove native C++ ABI, floating-point, atomics or libffi requirements.

Before submitting the source build:

- Inspect the frozen Debian rules for Zero architecture selection and cross-build
  support; add powerpcspe through a retained source patch where necessary.
- Resolve the native boot JDK separately from target runtime/development libraries.
- Qualify target libffi with the SPE calling convention, including floating-point
  arguments and returns. Retain the normal GCC14 ABI flags.
- Validate java -version, a compiled HelloWorld program, floating-point arithmetic
  and JNI/FFI behavior in the target environment before publishing packages.

Keep the requested full Java build distinct from gettext's supported nojava
profile, which permits unrelated base packages to proceed.

References:

- OpenJDK 21 Zero feature configuration:
  https://github.com/openjdk/jdk21u/blob/master/make/autoconf/jvm-features.m4
- Historical PPC64 port notes (not evidence of current SPE qualification):
  https://cr.openjdk.org/~simonis/tmp/README-ppc.html
- User-supplied JEP 501 reference: https://openjdk.org/jeps/501
  (page retrieval returned HTTP 403 during this review; no claims derived from it).
