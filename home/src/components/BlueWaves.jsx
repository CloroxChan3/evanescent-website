export default function BlueWaves({ sky }) {
  return (
    <div ref={sky} className="sky" aria-hidden="true">
      <svg
        className="wave-canvas"
        viewBox="0 0 1440 1000"
        preserveAspectRatio="xMidYMid slice"
        focusable="false"
      >
        <defs>
          <linearGradient id="wave-electric" x1="0%" y1="80%" x2="100%" y2="12%">
            <stop stopColor="#1644fb" stopOpacity=".36" />
            <stop offset=".44" stopColor="#275eff" stopOpacity=".70" />
            <stop offset=".72" stopColor="#16b5ff" stopOpacity=".86" />
            <stop offset="1" stopColor="#245cff" stopOpacity=".36" />
          </linearGradient>
          <linearGradient id="wave-cobalt">
            <stop stopColor="#182eab" stopOpacity=".29" />
            <stop offset=".36" stopColor="#2752ec" stopOpacity=".82" />
            <stop offset=".68" stopColor="#377dff" stopOpacity=".71" />
            <stop offset="1" stopColor="#1830cb" stopOpacity=".26" />
          </linearGradient>
          <linearGradient id="wave-sheen">
            <stop stopColor="#547cff" stopOpacity=".26" />
            <stop offset=".48" stopColor="#52d9ff" stopOpacity=".96" />
            <stop offset=".76" stopColor="#b1f4ff" stopOpacity=".86" />
            <stop offset="1" stopColor="#347fff" stopOpacity=".12" />
          </linearGradient>
        </defs>
        <g className="sky-wave sky-wave-back">
          <path
            fill="url(#wave-cobalt)"
            d="M-420 875C-20 465 197 470 456 548S805 741 1058 491s418-382 856-168v181c-385-194-525-78-734 97S844 855 563 729 160 671-142 931z"
          />
          <path
            fill="none"
            stroke="url(#wave-sheen)"
            strokeWidth="2"
            d="M-330 804C30 436 242 506 474 561S817 738 1062 489s431-342 817-157"
          />
        </g>
        <g className="sky-wave sky-wave-front">
          <path
            fill="url(#wave-electric)"
            d="M-444 631C-72 558 19 264 296 258c277-6 313 303 579 259 266-44 295-360 897-395l66 124c-478-38-606 284-914 356-304 70-441-279-663-271C42 340-93 657-369 710z"
          />
          <path
            fill="none"
            stroke="url(#wave-sheen)"
            strokeWidth="3"
            d="M-386 621C-63 558 19 264 296 258c277-6 313 303 579 259 266-44 295-360 897-395"
          />
          <path
            fill="none"
            stroke="url(#wave-sheen)"
            strokeWidth="1.5"
            opacity=".78"
            d="M-425 651C-81 599 27 294 290 288c270-6 345 294 600 242 254-52 334-348 898-350"
          />
          <path
            fill="none"
            stroke="url(#wave-sheen)"
            strokeWidth="1"
            opacity=".55"
            d="M-452 674C-51 640 8 303 285 311c256 7 361 293 622 247 290-51 301-337 885-341"
          />
        </g>
        <g className="sky-wave sky-wave-low">
          <path
            fill="none"
            stroke="url(#wave-sheen)"
            strokeWidth="2"
            d="M-430 1060C-38 694 249 754 505 820s412 69 603-85 387-311 719-191"
          />
          <path
            fill="none"
            stroke="url(#wave-cobalt)"
            strokeWidth="43"
            opacity=".46"
            d="M-430 1100C-38 734 249 794 505 860s412 69 603-85 387-311 719-191"
          />
        </g>
      </svg>
    </div>
  )
}
