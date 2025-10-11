using System;
using System.Reflection;

class Program
{
    static void Main(string[] args)
    {
        if (args.Length == 0)
        {
            Console.WriteLine("Usage: dotnet run <path-to-dll>");
            return;
        }

        string dllPath = args[0];

        if (!System.IO.File.Exists(dllPath))
        {
            Console.WriteLine($"File not found: {dllPath}");
            return;
        }

        try
        {
            Assembly rustAssembly = Assembly.LoadFrom(dllPath);
            Type? protocolType = rustAssembly.GetType("Rust.Protocol");

            if (protocolType == null)
            {
                Console.WriteLine($"Rust.Protocol not found in {dllPath}");
                return;
            }

            // Try field first
            FieldInfo? printableField = protocolType.GetField("printable", BindingFlags.Public | BindingFlags.Static);
            if (printableField != null)
            {
                object? rawValue = printableField.GetValue(null);
                string? value = rawValue as string;
                Console.WriteLine(value != null
                    ? $"[Field] printable: {value}"
                    : $"[Field] printable exists but is not a string.");
                return;
            }

            // Try property next
            PropertyInfo? printableProp = protocolType.GetProperty("printable", BindingFlags.Public | BindingFlags.Static);
            if (printableProp != null)
            {
                object? rawValue = printableProp.GetValue(null);
                string? value = rawValue as string;
                Console.WriteLine(value != null
                    ? $"[Property] printable: {value}"
                    : $"[Property] printable exists but is not a string.");
                return;
            }

            Console.WriteLine($"'printable' not found in Rust.Protocol from {dllPath}");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error loading {dllPath}: {ex.Message}");
        }
    }
}
