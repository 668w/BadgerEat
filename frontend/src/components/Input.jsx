export default function Input({ name, placeholder, type = "text", ...props }) {
  return (
    <input
      name={name}
      type={type}
      placeholder={placeholder}
      className="border border-gray-300 rounded-lg px-10 py-10 w-50 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400"
      {...props}
    />
  );
}
