export default function AISummary({ text }: { text: string }) {
  return (
    <div className="bg-black text-white p-4 rounded">
      <p className="font-mono whitespace-pre-wrap">{text}</p>
    </div>
  );
}
