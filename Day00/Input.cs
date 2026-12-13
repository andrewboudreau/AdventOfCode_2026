namespace Day00;

/// <summary>
/// The puzzle input: the file named by the first command-line argument (relative to the current
/// directory), or stdin when there is none (pipe a file in, or type it and end with Ctrl+Z, Enter).
/// It is read once and cached, so these methods can be called more than once and combined freely.
/// A blank line is one that is empty or only whitespace; CRLF and LF line endings both work.
/// </summary>
public static class Input
{
    /// <summary>Every non-blank line, in order.</summary>
    public static string[] ReadLines() => [.. AllLines.Where(line => !IsBlank(line))];

    /// <summary>
    /// Blocks of consecutive non-blank lines. Any run of blank lines separates two blocks, so leading,
    /// trailing and repeated blank lines never produce an empty record.
    /// </summary>
    public static string[][] ReadRecords()
    {
        string[] lines = AllLines;
        List<string[]> records = [];
        int start = 0;
        for (int i = 0; i <= lines.Length; i++)
        {
            if (i < lines.Length && !IsBlank(lines[i]))
            {
                continue;
            }

            if (i > start)
            {
                records.Add(lines[start..i]);
            }

            start = i + 1;
        }

        return [.. records];
    }

    private static string[] AllLines => field ??= Load();

    private static bool IsBlank(string line) => string.IsNullOrWhiteSpace(line);

    private static string[] Load()
    {
        string[] args = Environment.GetCommandLineArgs();   // [0] is the program itself
        if (args.Length > 1)
        {
            return File.ReadAllLines(args[1]);
        }

        List<string> lines = [];
        while (Console.ReadLine() is { } line)
        {
            lines.Add(line);
        }

        return [.. lines];
    }
}
