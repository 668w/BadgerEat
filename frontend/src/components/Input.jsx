export default function Input({ name, placeholder, type = "text", ...props }) {
  return (
    <input
      name={name}
      type={type}
      placeholder={placeholder}
      className="rounded-lg px-10 py-10 text-sm"
      style={{padding: '0.5rem'}}
      {...props}
    />
  );
}
