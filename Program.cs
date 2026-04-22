using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;

class Program
{
    static int Main(string[] args)
    {
        if (args.Length < 3)
        {
            Console.WriteLine("Usage:");
            Console.WriteLine("  compress c <inputFile> <outputFile.br>  -- compress a file");
            Console.WriteLine("  compress d <inputFile.br> <outputFile>  -- decompress a file");
            return 1;
        }

        string mode = args[0].ToLowerInvariant();
        string inputPath = args[1];
        string outputPath = args[2];

        if (!File.Exists(inputPath))
        {
            Console.Error.WriteLine($"Error: Input file not found: {inputPath}");
            return 1;
        }

        // Prevent overwriting a file with itself.
        if (Path.GetFullPath(inputPath) == Path.GetFullPath(outputPath))
        {
            Console.Error.WriteLine("Error: Input and output paths must be different.");
            return 1;
        }

        try
        {
            var sw = Stopwatch.StartNew();

            if (mode == "c")
            {
                Compress(inputPath, outputPath);
                sw.Stop();

                long inBytes  = new FileInfo(inputPath).Length;
                long outBytes = new FileInfo(outputPath).Length;
                double ratio  = inBytes == 0 ? 0 : (double)outBytes / inBytes * 100.0;

                Console.WriteLine($"Compressed:   {inBytes,14:N0} bytes  ->  {outBytes,14:N0} bytes  ({ratio:F1}%)  in {sw.ElapsedMilliseconds} ms");

                if (outBytes >= inBytes)
                    Console.WriteLine("Note: Output is not smaller — the file may already be highly compressed (e.g. a JPEG or ZIP).");
            }
            else if (mode == "d")
            {
                Decompress(inputPath, outputPath);
                sw.Stop();

                long inBytes  = new FileInfo(inputPath).Length;
                long outBytes = new FileInfo(outputPath).Length;
                Console.WriteLine($"Decompressed: {inBytes,14:N0} bytes  ->  {outBytes,14:N0} bytes  in {sw.ElapsedMilliseconds} ms");
            }
            else
            {
                Console.Error.WriteLine("Error: Invalid mode. Use 'c' to compress or 'd' to decompress.");
                return 1;
            }

            return 0;
        }
        catch (Exception ex)
        {
            // Clean up partial output on failure.
            if (File.Exists(outputPath))
            {
                try { File.Delete(outputPath); } catch { /* ignore */ }
            }
            Console.Error.WriteLine("Error: " + ex.Message);
            return 1;
        }
    }

    static void Compress(string inputPath, string outputPath)
    {
        using FileStream input  = File.OpenRead(inputPath);
        using FileStream output = File.Create(outputPath);

        // Write a small header: 1 byte version + 8 byte original file length.
        using var bw = new BinaryWriter(output, System.Text.Encoding.UTF8, leaveOpen: true);
        bw.Write((byte)1);                    // format version
        bw.Write(new FileInfo(inputPath).Length); // original size for reference
        bw.Flush();

        // Brotli at smallest-size (highest compression) level.
        using var brotli = new BrotliStream(output, CompressionLevel.SmallestSize, leaveOpen: false);
        input.CopyTo(brotli);
    }

    static void Decompress(string inputPath, string outputPath)
    {
        using FileStream input = File.OpenRead(inputPath);
        using var br = new BinaryReader(input, System.Text.Encoding.UTF8, leaveOpen: true);

        byte version = br.ReadByte();
        if (version != 1)
            throw new InvalidDataException($"Unsupported file version: {version}. Was this file compressed with a newer version?");

        long originalLength = br.ReadInt64();
        if (originalLength < 0)
            throw new InvalidDataException("Corrupt header: invalid original length.");

        using var brotli = new BrotliStream(input, CompressionMode.Decompress, leaveOpen: false);
        using FileStream output = File.Create(outputPath);
        brotli.CopyTo(output);
    }
}
