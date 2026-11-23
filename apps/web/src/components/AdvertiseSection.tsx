import React, { useEffect, useState } from 'react';
import { fetchPublicConfig } from '../api/config';
import { Button } from './ui/Button';
import { Card } from './ui/Card';

export const AdvertiseSection: React.FC = () => {
  const [advertisingEmail, setAdvertisingEmail] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [copyFeedback, setCopyFeedback] = useState<boolean>(false);
  const [fetchError, setFetchError] = useState<boolean>(false);

  useEffect(() => {
    let isMounted = true;
    fetchPublicConfig()
      .then((config) => {
        if (isMounted) {
          // Dynamic email directly from backend API
          setAdvertisingEmail(config.advertising_contact_email);
          setIsLoading(false);
        }
      })
      .catch(() => {
        if (isMounted) {
          setFetchError(true);
          setIsLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const handleOpenEmailClient = () => {
    if (!advertisingEmail) return;

    const subject = encodeURIComponent('Advertising Inquiry - Natively Platform');
    const body = encodeURIComponent(
      'Hello Natively Advertising Team,\n\n' +
        'I am interested in exploring advertising opportunities on the Natively platform.\n\n' +
        'Organization / Business Name: \n' +
        'Target Audience / Languages: \n' +
        'Desired Placement (Banner, Word Sponsor, Audio): \n' +
        'Estimated Campaign Flight / Budget: \n\n' +
        'Looking forward to connecting.\n\n' +
        'Best regards,\n'
    );

    const mailtoUrl = `mailto:${advertisingEmail}?subject=${subject}&body=${body}`;
    window.location.href = mailtoUrl;
  };

  const handleCopyEmail = () => {
    if (!advertisingEmail) return;
    navigator.clipboard.writeText(advertisingEmail).then(() => {
      setCopyFeedback(true);
      setTimeout(() => setCopyFeedback(false), 3000);
    });
  };

  return (
    <section id="advertise" className="w-full my-12 scroll-mt-20">
      <Card variant="inverted" className="relative overflow-hidden p-8 sm:p-12">
        {/* Subtle decorative grid indicator */}
        <div className="absolute top-0 right-0 p-4 font-mono text-[10px] text-cream/30 tracking-widest uppercase">
          COMMERCIAL // SPONSORSHIPS
        </div>

        <div className="max-w-3xl">
          <p className="font-mono text-xs uppercase tracking-widest text-primaryRed font-semibold mb-2">
            PARTNER WITH US
          </p>
          <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-cream mb-4 font-sans">
            Advertise with Natively
          </h2>
          <p className="text-sm sm:text-base text-cream/80 leading-relaxed mb-6">
            Natively connects multilingual learners, global travelers, and language enthusiasts
            exploring Nepali, English, and international languages. We offer high-impact,
            contextual advertising placements including editorial headword sponsorships, premium
            search banners, and audio brand spots.
          </p>

          <div className="border-t border-cream/15 pt-6 pb-2">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <p className="text-xs font-mono uppercase tracking-wider text-cream/60 mb-1">
                  OFFICIAL ADVERTISING CONTACT
                </p>
                {isLoading ? (
                  <p className="font-mono text-sm text-cream/50 animate-pulse">
                    LOADING SECURE CHANNEL...
                  </p>
                ) : fetchError ? (
                  <p className="font-mono text-sm text-primaryRed">
                    UNABLE TO LOAD CONTACT GATEWAY. PLEASE REFRESH.
                  </p>
                ) : (
                  <p className="font-mono text-sm font-semibold text-cream selection:bg-primaryRed">
                    {advertisingEmail}
                  </p>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <Button
                  variant="primary"
                  size="md"
                  onClick={handleOpenEmailClient}
                  disabled={isLoading || !advertisingEmail}
                >
                  CONTACT ADVERTISING TEAM
                </Button>

                {/* Graceful Fallback: Direct Clipboard Action */}
                <Button
                  variant="outline"
                  size="md"
                  onClick={handleCopyEmail}
                  disabled={isLoading || !advertisingEmail}
                  className="!border-cream/40 !text-cream hover:!bg-cream hover:!text-navy"
                >
                  {copyFeedback ? 'COPIED TO CLIPBOARD' : 'COPY EMAIL ADDRESS'}
                </Button>
              </div>
            </div>

            <p className="text-[11px] font-mono text-cream/50 mt-4">
              Clicking initiates a pre-formatted inquiry draft in your default email client. If no
              desktop mail client is configured, use the Copy button to reach our partnership team directly.
            </p>
          </div>
        </div>
      </Card>
    </section>
  );
};
