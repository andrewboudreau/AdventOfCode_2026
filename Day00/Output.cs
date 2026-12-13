namespace Day00;

/// <summary>Printing answers.</summary>
public static class Output
{
    /// <summary>Writes one line describing <paramref name="source"/>: <c>answer.ToConsole(x => $"Part 1: {x}")</c>.</summary>
    public static void ToConsole<T>(this T source, Func<T, string> render)
        => Console.WriteLine(render(source));
}
