interface NorthSupportLogoProps {
  size?: "sm" | "md" | "lg";
  showWordmark?: boolean;
}

const ICON_SIZE: Record<NonNullable<NorthSupportLogoProps["size"]>, number> = {
  sm: 28,
  md: 32,
  lg: 44,
};

export function NorthSupportLogo({
  size = "md",
  showWordmark = true,
}: NorthSupportLogoProps) {
  const dimension = ICON_SIZE[size];

  return (
    <span className={`north-logo north-logo-${size}`}>
      <svg
        viewBox="0 0 36 36"
        fill="none"
        width={dimension}
        height={dimension}
        className="north-logo-mark"
        aria-hidden="true"
      >
        <rect width="36" height="36" rx="9" fill="#111827" />
        <path
          d="M11 25V11L21 21.5V11H24.5V25L14.5 14.5V25H11Z"
          fill="#FFFFFF"
        />
        <circle cx="27.5" cy="8.5" r="2.5" fill="#3B82F6" />
      </svg>

      {showWordmark && (
        <span className="north-logo-text">
          <span className="north-logo-brand">North Electronics</span>
          <span className="north-logo-tag">Support</span>
        </span>
      )}
    </span>
  );
}
