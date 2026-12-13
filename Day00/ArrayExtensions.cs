namespace Day00;

/// <summary>Array helpers.</summary>
public static class ArrayExtensions
{
    /// <summary>
    /// Lets a two-part split be deconstructed: <c>var (id, rest) = line.Split('-');</c>
    /// Throws <see cref="FormatException"/> unless there are exactly two parts.
    /// </summary>
    public static void Deconstruct<T>(this T[] source, out T first, out T second)
    {
        if (source is not [var a, var b])
        {
            throw new FormatException($"Expected 2 parts but found {source.Length}.");
        }

        (first, second) = (a, b);
    }
}
