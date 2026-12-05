import { Highlight, themes } from "prism-react-renderer";

const squash = (s) => s.replace(/\s+/g, "");

export default function CodeViewer({ code, startLine, quote }) {
  const q = squash(quote || "");
  return (
    <Highlight theme={themes.vsDark} code={code} language="python">
      {({ style, tokens, getLineProps, getTokenProps }) => (
        <pre className="code" style={style}>
          {tokens.map((line, i) => {
            const text = line.map((t) => t.content).join("");
            const s = squash(text);
            const hit = s.length >= 5 && q.includes(s);
            return (
              <div
                key={i}
                {...getLineProps({ line })}
                className={"code-line" + (hit ? " hit" : "")}
              >
                <span className="ln">{startLine + i}</span>
                {line.map((token, k) => (
                  <span key={k} {...getTokenProps({ token })} />
                ))}
              </div>
            );
          })}
        </pre>
      )}
    </Highlight>
  );
}