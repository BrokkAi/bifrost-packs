using System;
using System.CodeDom.Compiler;

namespace Verify.Code
{
    public sealed class TransformProbe
    {
        public void Trimmed(CodeDomProvider provider, CompilerParameters options)
        {
            provider.CompileAssemblyFromSource(options, Environment.GetEnvironmentVariable("BIFROST_UNTRUSTED").Trim());
        }

        public void Templated(CodeDomProvider provider, CompilerParameters options)
        {
            provider.CompileAssemblyFromSource(options, "return {body};".Replace("{body}", Environment.GetEnvironmentVariable("BIFROST_UNTRUSTED")));
        }
    }
}
