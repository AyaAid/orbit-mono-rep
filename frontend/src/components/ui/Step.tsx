import iconCheck from '../../assets/icon-check.svg';
import iconCross from '../../assets/icon-cross.svg';
import stepCurrent from '../../assets/step-current.svg';
import { classNames } from './classNames';
import styles from './Step.module.css';

export type StepState = 'done' | 'current' | 'pending' | 'failed';

interface StepProps {
  state: StepState;
  label: string;
  caption: string;
  isReached?: boolean;
}

export default function Step({ state, label, caption, isReached = false }: StepProps) {
  return (
    <li
      className={classNames(styles.step, styles[state])}
      aria-current={isReached ? 'step' : undefined}
    >
      <span className={styles.indicator}>
        {state === 'done' && <img src={iconCheck} alt="" />}
        {state === 'failed' && <img src={iconCross} alt="" />}
        {state === 'current' && <img src={stepCurrent} alt="" />}
      </span>
      <span className={styles.label}>{label}</span>
      <span className={styles.caption}>{caption}</span>
    </li>
  );
}
