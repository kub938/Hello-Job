import React from "react";

interface DetailModalProps {
  isOpen: boolean;
  onClose: () => void;
  children: React.ReactNode;
  width?: string;
  height?: string;
}

function DetailModal({ isOpen, onClose, children }: DetailModalProps) {
  if (!isOpen) return null;

  return (
    <div
      className="modal-overlay gap-4 flex items-end justify-center"
      role="dialog"
      aria-modal="true"
    >
      <div className="relative">
        {children}
        <button
          type="button"
          onClick={onClose}
          aria-label="닫기"
          className="absolute top-3 right-4 z-10 w-8 h-8 flex items-center justify-center rounded-full text-xl text-[#6E7180] hover:bg-black/5"
        >
          ✕
        </button>
      </div>
    </div>
  );
}

export default DetailModal;
